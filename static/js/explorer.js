/*
 * DataDocks - static/js/explorer.js
 * -------------------------------------
 * Renders folders + files for the current view (My Files / Favorites /
 * Recent / Trash), and wires up every file/folder action: open, preview,
 * download, rename, move, copy, favorite, delete/restore/delete forever,
 * search, breadcrumb navigation, and grid/list switching.
 */

window.DD = window.DD || {};

DD.explorer = (function () {
  let currentFiles = [];
  let currentFolders = [];
  let searchTimer = null;

  async function refresh() {
    const { view, folderId } = DD.state;
    try {
      let files, folders = [];

      if (view === "files") {
        const q = new URLSearchParams({ view: "all" });
        if (folderId) q.set("folder_id", folderId);
        const [filesRes, foldersRes] = await Promise.all([
          DD.api("GET", `/api/files?${q.toString()}`),
          DD.api("GET", `/api/folders${folderId ? `?parent_id=${folderId}` : ""}`),
        ]);
        files = filesRes.files;
        folders = foldersRes.folders;
        await renderBreadcrumb();
      } else {
        const res = await DD.api("GET", `/api/files?view=${view}`);
        files = res.files;
      }

      currentFiles = files;
      currentFolders = folders;
      render();
    } catch (err) {
      DD.toast(err.message, "error");
    }
  }

  async function renderBreadcrumb() {
    const el = document.getElementById("breadcrumb");
    if (!DD.state.folderId) {
      el.innerHTML = `<button class="breadcrumb-item is-current" disabled>My Files</button>`;
      return;
    }
    try {
      const { path } = await DD.api("GET", `/api/folder/${DD.state.folderId}/path`);
      const crumbs = [{ id: null, name: "My Files" }, ...path];
      el.innerHTML = crumbs.map((c, i) => {
        const isLast = i === crumbs.length - 1;
        return `${i > 0 ? '<span class="breadcrumb-sep">/</span>' : ""}<button class="breadcrumb-item${isLast ? " is-current" : ""}" data-folder="${c.id ?? ""}" ${isLast ? "disabled" : ""}>${escapeHtml(c.name)}</button>`;
      }).join("");
      el.querySelectorAll(".breadcrumb-item:not(:disabled)").forEach((btn) => {
        btn.addEventListener("click", () => {
          DD.state.folderId = btn.dataset.folder || null;
          refresh();
        });
      });
    } catch (err) {
      el.innerHTML = `<button class="breadcrumb-item is-current" disabled>My Files</button>`;
    }
  }

  function render() {
    const folderGrid = document.getElementById("folderGrid");
    const fileGrid = document.getElementById("fileGrid");
    const emptyState = document.getElementById("emptyState");

    folderGrid.hidden = currentFolders.length === 0;
    folderGrid.innerHTML = currentFolders.map((f) => `
      <button class="folder-card" data-id="${f.id}">
        ${DD.folderIconSvg()}
        <span class="folder-card-name">${escapeHtml(f.name)}</span>
        <span class="folder-card-menu icon-btn icon-btn-sm" data-icon="sliders" data-menu-for="${f.id}"></span>
      </button>`).join("");
    DD.applyIcons(folderGrid);

    folderGrid.querySelectorAll(".folder-card").forEach((card) => {
      card.addEventListener("click", (e) => {
        if (e.target.closest("[data-menu-for]")) return;
        DD.state.folderId = card.dataset.id;
        refresh();
      });
      card.addEventListener("contextmenu", (e) => {
        e.preventDefault();
        openFolderMenu(e.clientX, e.clientY, currentFolders.find((f) => f.id === card.dataset.id));
      });
    });
    folderGrid.querySelectorAll("[data-menu-for]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const rect = btn.getBoundingClientRect();
        openFolderMenu(rect.left, rect.bottom, currentFolders.find((f) => f.id === btn.dataset.menuFor));
      });
    });

    fileGrid.className = `file-grid${DD.state.displayMode === "list" ? " is-list" : ""}`;
    fileGrid.innerHTML = currentFiles.map(renderFileCard).join("");
    DD.applyIcons(fileGrid);
    wireFileCards();

    const nothing = currentFiles.length === 0 && currentFolders.length === 0;
    emptyState.hidden = !nothing;
    if (nothing) {
      const titles = {
        files: ["No files here yet", "Upload a file or drag one into this window to get started."],
        favorites: ["No favorites yet", "Star a file to pin it here for quick access."],
        recent: ["Nothing recent", "Files you open or edit will show up here."],
        trash: ["Trash is empty", "Deleted files land here before they're gone for good."],
      };
      const [title, body] = titles[DD.state.view] || titles.files;
      document.getElementById("emptyTitle").textContent = title;
      document.getElementById("emptyBody").textContent = body;
      document.getElementById("emptyState").querySelector(".empty-icon").dataset.icon =
        DD.state.view === "trash" ? "trash" : "folder-open";
      DD.applyIcons(emptyState);
    }
  }

  function renderFileCard(f) {
    const thumb = f.category === "image"
      ? `<img src="/api/preview/${f.id}" loading="lazy" alt="">`
      : DD.fileIconSvg(f.category, f.extension);
    return `
      <div class="file-card" data-id="${f.id}">
        <div class="file-thumb">${thumb}</div>
        <span class="file-card-name">${escapeHtml(f.filename)}</span>
        <span class="file-card-meta">${DD.formatBytes(f.size)}</span>
        <button class="file-card-favorite${f.favorite ? " is-favorite" : ""}" data-fav="${f.id}" aria-label="Toggle favorite"></button>
      </div>`;
  }

  function wireFileCards() {
    document.querySelectorAll(".file-card").forEach((card) => {
      const record = currentFiles.find((f) => f.id === card.dataset.id);
      card.addEventListener("click", (e) => {
        if (e.target.closest("[data-fav]")) return;
        openPreview(record);
      });
      card.addEventListener("contextmenu", (e) => {
        e.preventDefault();
        openFileMenu(e.clientX, e.clientY, record);
      });
    });
    document.querySelectorAll("[data-fav]").forEach((btn) => {
      btn.addEventListener("click", async (e) => {
        e.stopPropagation();
        try {
          await DD.api("POST", `/api/favorite/${btn.dataset.fav}`);
          refresh();
        } catch (err) { DD.toast(err.message, "error"); }
      });
    });
  }

  /* ------------------------- Context menus ------------------------- */
  function openFileMenu(x, y, record) {
    const trashed = record.trashed;
    const items = trashed ? [
      { icon: "refresh", label: "Restore", action: "restore", onSelect: () => restoreFile(record.id) },
      { icon: "trash", label: "Delete forever", danger: true, action: "wipe", onSelect: () => permanentDelete(record.id) },
    ] : [
      { icon: "preview", label: "Preview", onSelect: () => openPreview(record) },
      { icon: "download", label: "Download", onSelect: () => downloadFile(record.id) },
      { sep: true },
      { icon: "star", label: record.favorite ? "Remove favorite" : "Add to favorites", onSelect: () => toggleFavorite(record.id) },
      { icon: "rename", label: "Rename", onSelect: () => openRenameModal(record) },
      { icon: "move", label: "Move to…", onSelect: () => openMoveModal(record) },
      { icon: "copy", label: "Make a copy", onSelect: () => copyFile(record.id) },
      { sep: true },
      { icon: "trash", label: "Delete", danger: true, onSelect: () => deleteFile(record.id) },
    ];
    DD.showContextMenu(x, y, items);
  }

  function openFolderMenu(x, y, folder) {
    DD.showContextMenu(x, y, [
      { icon: "rename", label: "Rename", onSelect: () => openRenameModal(folder, true) },
      { icon: "trash", label: "Delete", danger: true, onSelect: () => deleteFolder(folder.id) },
    ]);
  }

  /* ------------------------- Actions ------------------------- */
  async function toggleFavorite(id) {
    try { await DD.api("POST", `/api/favorite/${id}`); refresh(); }
    catch (err) { DD.toast(err.message, "error"); }
  }

  function downloadFile(id) {
    window.location.href = `/api/download/${id}`;
  }

  async function deleteFile(id) {
    try { await DD.api("DELETE", `/api/delete/${id}`); DD.toast("Moved to trash", "success"); refresh(); }
    catch (err) { DD.toast(err.message, "error"); }
  }

  async function restoreFile(id) {
    try { await DD.api("POST", `/api/restore/${id}`); DD.toast("Restored", "success"); refresh(); }
    catch (err) { DD.toast(err.message, "error"); }
  }

  async function permanentDelete(id) {
    if (!confirm("Delete this file forever? This cannot be undone.")) return;
    try { await DD.api("DELETE", `/api/permanent/${id}`); DD.toast("Deleted forever", "success"); refresh(); }
    catch (err) { DD.toast(err.message, "error"); }
  }

  async function copyFile(id) {
    try { await DD.api("POST", `/api/copy/${id}`); DD.toast("Copy created", "success"); refresh(); }
    catch (err) { DD.toast(err.message, "error"); }
  }

  async function deleteFolder(id) {
    if (!confirm("Delete this folder and everything inside it? Items go to Trash.")) return;
    try { await DD.api("DELETE", `/api/folder/${id}`); DD.toast("Folder moved to trash", "success"); refresh(); }
    catch (err) { DD.toast(err.message, "error"); }
  }

  /* ------------------------- Rename modal ------------------------- */
  let renameTarget = null;
  function openRenameModal(record, isFolder) {
    renameTarget = { id: record.id, isFolder: !!isFolder };
    document.getElementById("renameModalTitle").textContent = isFolder ? "Rename folder" : "Rename file";
    const input = document.getElementById("renameInput");
    input.value = isFolder ? record.name : record.filename;
    DD.openModal("renameModal");
    setTimeout(() => { input.focus(); input.select(); }, 30);
  }

  async function confirmRename() {
    const name = document.getElementById("renameInput").value.trim();
    if (!name || !renameTarget) return;
    try {
      const url = renameTarget.isFolder ? `/api/folder/${renameTarget.id}` : `/api/rename/${renameTarget.id}`;
      await DD.api("PATCH", url, { name });
      DD.toast("Renamed", "success");
      DD.closeModal();
      refresh();
    } catch (err) { DD.toast(err.message, "error"); }
  }

  /* ------------------------- Move modal ------------------------- */
  let moveTarget = null;
  let moveSelection = null;
  async function openMoveModal(record) {
    moveTarget = record.id;
    moveSelection = record.folder_id;
    try {
      const { folders } = await DD.api("GET", "/api/folders/all");
      const list = document.getElementById("moveFolderList");
      const options = [{ id: null, name: "My Files (root)" }, ...folders];
      list.innerHTML = options.map((f) => `
        <button class="move-folder-item${f.id === moveSelection ? " is-selected" : ""}" data-id="${f.id ?? ""}">
          ${DD.folderIconSvg()}<span>${escapeHtml(f.name)}</span>
        </button>`).join("");
      list.querySelectorAll(".move-folder-item").forEach((btn) => {
        btn.addEventListener("click", () => {
          moveSelection = btn.dataset.id || null;
          list.querySelectorAll(".move-folder-item").forEach((b) => b.classList.toggle("is-selected", b === btn));
        });
      });
      DD.openModal("moveModal");
    } catch (err) { DD.toast(err.message, "error"); }
  }

  async function confirmMove() {
    if (!moveTarget) return;
    try {
      await DD.api("POST", `/api/move/${moveTarget}`, { folder_id: moveSelection });
      DD.toast("Moved", "success");
      DD.closeModal();
      refresh();
    } catch (err) { DD.toast(err.message, "error"); }
  }

  /* ------------------------- Preview ------------------------- */
  async function openPreview(record) {
    document.getElementById("previewFileName").textContent = record.filename;
    document.getElementById("previewDownloadBtn").onclick = () => downloadFile(record.id);
    const body = document.getElementById("previewModalBody");
    body.innerHTML = `<p class="empty-body">Loading preview…</p>`;
    DD.openModal("previewModal");

    if (!record.preview_supported) {
      body.innerHTML = `
        <div class="preview-unsupported">
          <p>This file cannot be previewed.</p>
          <button class="btn btn-accent" data-icon="download" id="unsupportedDownload"><span>Download</span></button>
        </div>`;
      DD.applyIcons(body);
      document.getElementById("unsupportedDownload").addEventListener("click", () => downloadFile(record.id));
      return;
    }

    const url = `/api/preview/${record.id}`;
    if (record.category === "image") {
      body.innerHTML = `<img src="${url}" alt="${escapeHtml(record.filename)}">`;
    } else if (record.category === "video") {
      body.innerHTML = `<video src="${url}" controls autoplay></video>`;
    } else if (record.category === "audio") {
      body.innerHTML = `<audio src="${url}" controls autoplay></audio>`;
    } else if (record.extension === "pdf") {
      body.innerHTML = `<iframe src="${url}" title="${escapeHtml(record.filename)}"></iframe>`;
    } else {
      // Text / code - fetch raw content and run the lightweight highlighter.
      try {
        const data = await DD.api("GET", `/api/preview/${record.id}/text`);
        body.innerHTML = `<pre class="preview-code">${highlight(data.content, data.extension)}</pre>`;
      } catch (err) {
        body.innerHTML = `
          <div class="preview-unsupported">
            <p>${escapeHtml(err.message)}</p>
            <button class="btn btn-accent" data-icon="download" id="unsupportedDownload2"><span>Download</span></button>
          </div>`;
        DD.applyIcons(body);
        document.getElementById("unsupportedDownload2").addEventListener("click", () => downloadFile(record.id));
      }
    }
  }

  /* Minimal dependency-free syntax highlighter: comments, strings,
     numbers, and a small keyword set. Good enough for a quick glance,
     not a full grammar - keeps the app free of external JS libraries. */
  const KEYWORDS = new Set([
    "function", "return", "if", "else", "for", "while", "const", "let", "var",
    "class", "def", "import", "from", "as", "try", "except", "catch", "finally",
    "public", "private", "static", "void", "int", "string", "bool", "true",
    "false", "null", "None", "True", "False", "self", "this", "new", "async",
    "await", "export", "default", "struct", "impl", "fn", "pub", "use",
  ]);

  function highlight(code, ext) {
    const escaped = escapeHtml(code);
    return escaped
      .replace(/(#.*|\/\/.*)/g, '<span class="tok-com">$1</span>')
      .replace(/(&quot;.*?&quot;|&#39;.*?&#39;)/g, '<span class="tok-str">$1</span>')
      .replace(/\b(\d+(\.\d+)?)\b/g, '<span class="tok-num">$1</span>')
      .replace(new RegExp(`\\b(${[...KEYWORDS].join("|")})\\b`, "g"), '<span class="tok-kw">$1</span>');
  }

  /* ------------------------- Search ------------------------- */
  function wireSearch() {
    document.getElementById("searchInput").addEventListener("input", (e) => {
      clearTimeout(searchTimer);
      const q = e.target.value.trim();
      searchTimer = setTimeout(async () => {
        if (!q) { refresh(); return; }
        try {
          const res = await DD.api("GET", `/api/search?q=${encodeURIComponent(q)}`);
          currentFiles = res.files;
          currentFolders = DD.state.view === "files" ? res.folders : [];
          render();
        } catch (err) { DD.toast(err.message, "error"); }
      }, 250);
    });
  }

  /* ------------------------- View switch ------------------------- */
  function wireViewSwitch() {
    document.getElementById("gridViewBtn").addEventListener("click", () => setDisplayMode("grid"));
    document.getElementById("listViewBtn").addEventListener("click", () => setDisplayMode("list"));
  }
  function setDisplayMode(mode) {
    DD.state.displayMode = mode;
    document.getElementById("gridViewBtn").classList.toggle("is-active", mode === "grid");
    document.getElementById("listViewBtn").classList.toggle("is-active", mode === "list");
    render();
  }

  /* ------------------------- New folder / refresh / trash ------------------------- */
  function wireToolbar() {
    document.getElementById("newFolderBtn").addEventListener("click", () => {
      document.getElementById("newFolderInput").value = "";
      DD.openModal("newFolderModal");
      setTimeout(() => document.getElementById("newFolderInput").focus(), 30);
    });
    document.getElementById("confirmNewFolder").addEventListener("click", async () => {
      const name = document.getElementById("newFolderInput").value.trim();
      if (!name) return;
      try {
        await DD.api("POST", "/api/folder", { name, parent_id: DD.state.folderId });
        DD.toast("Folder created", "success");
        DD.closeModal();
        refresh();
      } catch (err) { DD.toast(err.message, "error"); }
    });
    document.getElementById("refreshBtn").addEventListener("click", refresh);
    document.getElementById("confirmRename").addEventListener("click", confirmRename);
    document.getElementById("confirmMove").addEventListener("click", confirmMove);
    document.getElementById("emptyTrashBtn").addEventListener("click", async () => {
      if (!confirm("Permanently delete everything in Trash? This cannot be undone.")) return;
      try {
        const res = await DD.api("POST", "/api/trash/empty");
        DD.toast(`Deleted ${res.count} item(s) forever`, "success");
        refresh();
      } catch (err) { DD.toast(err.message, "error"); }
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    wireSearch();
    wireViewSwitch();
    wireToolbar();
  });

  return { refresh, openPreview, currentFolderId: () => DD.state.folderId };
})();
