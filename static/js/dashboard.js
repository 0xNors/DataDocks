/*
 * DataDocks - static/js/dashboard.js
 * -------------------------------------
 * Shared app infrastructure: global state, the fetch wrapper every other
 * script uses to talk to the API, toasts, modals, the context menu,
 * icon application, sidebar/view routing, and the Dashboard + Settings
 * view renderers. explorer.js and upload.js build on top of window.DD.
 */

window.DD = window.DD || {};

DD.state = {
  view: "dashboard",       // dashboard | files | favorites | recent | trash | settings
  folderId: null,          // current folder when view === "files"
  breadcrumb: [],
  displayMode: "grid",     // grid | list
  contextTarget: null,     // {type: 'file'|'folder', id, record}
};

/* ---------------------------------------------------------------------
   API helper
   --------------------------------------------------------------------- */
DD.api = async function (method, url, body) {
  const opts = { method, headers: {} };
  if (body !== undefined) {
    opts.headers["Content-Type"] = "application/json";
    opts.body = JSON.stringify(body);
  }
  const res = await fetch(url, opts);
  let data = null;
  try { data = await res.json(); } catch (e) { /* no body */ }
  if (!res.ok) {
    const message = (data && data.detail) || `Request failed (${res.status})`;
    throw new Error(message);
  }
  return data;
};

/* ---------------------------------------------------------------------
   Formatting helpers
   --------------------------------------------------------------------- */
DD.formatBytes = function (bytes) {
  if (!bytes || bytes <= 0) return "0 B";
  const units = ["B", "KB", "MB", "GB", "TB"];
  const i = Math.min(units.length - 1, Math.floor(Math.log(bytes) / Math.log(1024)));
  const val = bytes / Math.pow(1024, i);
  return `${val >= 100 || i === 0 ? Math.round(val) : val.toFixed(1)} ${units[i]}`;
};

DD.formatRelativeTime = function (isoString) {
  const then = new Date(isoString).getTime();
  const diffSec = Math.max(0, Math.floor((Date.now() - then) / 1000));
  if (diffSec < 5) return "just now";
  if (diffSec < 60) return `${diffSec}s ago`;
  const diffMin = Math.floor(diffSec / 60);
  if (diffMin < 60) return `${diffMin}m ago`;
  const diffHr = Math.floor(diffMin / 60);
  if (diffHr < 24) return `${diffHr}h ago`;
  const diffDay = Math.floor(diffHr / 24);
  if (diffDay < 30) return `${diffDay}d ago`;
  return new Date(isoString).toLocaleDateString();
};

DD.formatUptime = function (seconds) {
  const d = Math.floor(seconds / 86400);
  const h = Math.floor((seconds % 86400) / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  if (d > 0) return `${d}d ${h}h`;
  if (h > 0) return `${h}h ${m}m`;
  return `${m}m`;
};

/* ---------------------------------------------------------------------
   Icons - apply CSS mask icons to every [data-icon] element
   --------------------------------------------------------------------- */
DD.applyIcons = function (root) {
  (root || document).querySelectorAll("[data-icon]").forEach((el) => {
    el.style.setProperty("--icon", `var(--i-${el.dataset.icon})`);
  });
};

DD.iconStyle = function (name) {
  return `--icon:var(--i-${name})`;
};

/* Small colored glyph used inside file cards. category drives the color
   via a CSS class; the extension is printed as a short mono label. */
DD.CATEGORY_COLORS = {
  document: "#7F9CF5", office: "#22D3C8", image: "#FFB454", video: "#FF8A65",
  audio: "#9B8CFF", archive: "#C99B5A", programming: "#22D3C8", database: "#5DCAA5",
  configuration: "#8B96A8", system: "#FF6B6B", virtual_machine: "#7F9CF5",
  design: "#FF6B9B", security: "#FF6B6B", font: "#9B8CFF", other: "#7C8AA0",
};

DD.fileIconSvg = function (category, extension) {
  const color = DD.CATEGORY_COLORS[category] || DD.CATEGORY_COLORS.other;
  const ext = (extension || "").slice(0, 4).toUpperCase();
  return `<svg class="file-icon-glyph" viewBox="0 0 40 40" style="--cat-color:${color}">
    <path class="fi-body" d="M9 3h14l8 8v24a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Z"/>
    <path class="fi-fold" d="M23 3v8h8"/>
    <path d="M9 3h14l8 8v24a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Z" fill="none" stroke="${color}" stroke-width="1.6" opacity="0.85"/>
    ${ext ? `<text x="20" y="27" text-anchor="middle" class="fi-ext">${ext}</text>` : ""}
  </svg>`;
};

DD.folderIconSvg = function () {
  return `<svg class="folder-icon" viewBox="0 0 24 24">
    <path class="folder-back" d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v1H3V7Z"/>
    <path class="folder-front" d="M3 9h18v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V9Z"/>
  </svg>`;
};

/* ---------------------------------------------------------------------
   Toasts
   --------------------------------------------------------------------- */
DD.toast = function (message, type) {
  const container = document.getElementById("toastContainer");
  const el = document.createElement("div");
  el.className = `toast${type ? ` is-${type}` : ""}`;
  el.textContent = message;
  container.appendChild(el);
  setTimeout(() => {
    el.style.opacity = "0";
    el.style.transition = "opacity 0.25s ease";
    setTimeout(() => el.remove(), 260);
  }, 3200);
};

/* ---------------------------------------------------------------------
   Modals
   --------------------------------------------------------------------- */
DD.openModal = function (id) {
  document.getElementById("modalBackdrop").hidden = false;
  document.querySelectorAll(".modal").forEach((m) => (m.hidden = m.id !== id));
};

DD.closeModal = function () {
  document.getElementById("modalBackdrop").hidden = true;
  document.querySelectorAll(".modal").forEach((m) => (m.hidden = true));
  const body = document.getElementById("previewModalBody");
  if (body) body.innerHTML = ""; // stop any playing media
};

/* ---------------------------------------------------------------------
   Context menu
   --------------------------------------------------------------------- */
DD.showContextMenu = function (x, y, items) {
  const menu = document.getElementById("contextMenu");
  menu.innerHTML = items
    .map((item) => {
      if (item.sep) return `<div class="context-menu-sep"></div>`;
      return `<button class="context-menu-item${item.danger ? " is-danger" : ""}" data-action="${item.action}" style="${DD.iconStyle(item.icon)}">${item.label}</button>`;
    })
    .join("");
  menu.hidden = false;
  const rect = menu.getBoundingClientRect();
  const maxX = window.innerWidth - rect.width - 10;
  const maxY = window.innerHeight - rect.height - 10;
  menu.style.left = `${Math.min(x, maxX)}px`;
  menu.style.top = `${Math.min(y, maxY)}px`;

  menu.querySelectorAll(".context-menu-item").forEach((btn, i) => {
    const item = items.filter((it) => !it.sep)[i];
    btn.addEventListener("click", () => {
      DD.hideContextMenu();
      item.onSelect && item.onSelect();
    });
  });
};

DD.hideContextMenu = function () {
  document.getElementById("contextMenu").hidden = true;
};

document.addEventListener("click", (e) => {
  const menu = document.getElementById("contextMenu");
  if (menu && !menu.hidden && !menu.contains(e.target)) DD.hideContextMenu();
});
document.addEventListener("contextmenu", (e) => {
  // Only our explicit triggers open the menu; suppress the native one
  // over cards so both menus don't fight for space.
  if (e.target.closest(".file-card, .folder-card")) e.preventDefault();
});

/* ---------------------------------------------------------------------
   Sidebar / view routing
   --------------------------------------------------------------------- */
function setActiveView(view) {
  DD.state.view = view;
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.classList.toggle("is-active", btn.dataset.view === view);
  });

  document.getElementById("view-dashboard").hidden = view !== "dashboard";
  document.getElementById("view-explorer").hidden = !["files", "favorites", "recent", "trash"].includes(view);
  document.getElementById("view-settings").hidden = view !== "settings";

  const toolbar = document.getElementById("toolbar");
  toolbar.style.display = view === "settings" || view === "dashboard" ? "none" : "flex";

  document.getElementById("breadcrumb").hidden = view !== "files";
  document.getElementById("newFolderBtn").disabled = view !== "files";
  document.getElementById("trashBanner").hidden = view !== "trash";

  if (view === "dashboard") renderDashboard();
  if (view === "settings") renderSettings();
  if (["files", "favorites", "recent", "trash"].includes(view)) {
    if (view !== "files") { DD.state.folderId = null; DD.state.breadcrumb = []; }
    DD.explorer.refresh();
  }
}

/* ---------------------------------------------------------------------
   Dashboard view
   --------------------------------------------------------------------- */
async function renderDashboard() {
  try {
    const status = await DD.api("GET", "/api/status");
    document.getElementById("statFileCount").textContent = status.file_count;
    document.getElementById("statFolderCount").textContent = status.folder_count;
    document.getElementById("statStorageUsed").textContent = DD.formatBytes(status.used_bytes);
    document.getElementById("statTrashCount").textContent = status.trash_count;

    const recent = await DD.api("GET", "/api/files?view=recent");
    const list = document.getElementById("dashboardRecent");
    if (recent.files.length === 0) {
      list.innerHTML = `<p class="empty-body">No activity yet - upload a file to get started.</p>`;
    } else {
      list.innerHTML = recent.files.slice(0, 8).map((f) => `
        <div class="mini-file-row" data-id="${f.id}">
          <span class="mfr-icon" data-icon="${f.category === "other" ? "generic" : "generic"}"></span>
          <span class="mfr-name">${escapeHtml(f.filename)}</span>
          <span class="mfr-meta">${DD.formatRelativeTime(f.accessed_at)}</span>
        </div>`).join("");
      DD.applyIcons(list);
      list.querySelectorAll(".mini-file-row").forEach((row) => {
        row.addEventListener("click", () => {
          const rec = recent.files.find((f) => f.id === row.dataset.id);
          DD.explorer.openPreview(rec);
        });
      });
    }

    const allActive = await DD.api("GET", "/api/files?view=all&folder_id=");
    // Category breakdown across every non-trashed file, regardless of folder.
    const everything = await DD.api("GET", "/api/search?q=");
    const byCat = {};
    everything.files.forEach((f) => { byCat[f.category] = (byCat[f.category] || 0) + f.size; });
    const total = Object.values(byCat).reduce((a, b) => a + b, 0) || 1;
    const rows = Object.entries(byCat).sort((a, b) => b[1] - a[1]).slice(0, 6);
    const catEl = document.getElementById("categoryBreakdown");
    catEl.innerHTML = rows.length
      ? rows.map(([cat, size]) => `
        <div class="cat-row">
          <span class="cat-name">${cat.replace("_", " ")}</span>
          <span class="cat-bar-track"><span class="cat-bar-fill" style="width:${Math.round((size / total) * 100)}%"></span></span>
          <span class="cat-size">${DD.formatBytes(size)}</span>
        </div>`).join("")
      : `<p class="empty-body">Nothing stored yet.</p>`;
  } catch (err) {
    DD.toast(err.message, "error");
  }
}

/* ---------------------------------------------------------------------
   Settings view
   --------------------------------------------------------------------- */
async function renderSettings() {
  try {
    const status = await DD.api("GET", "/api/status");
    document.getElementById("settingsVersion").textContent = status.version;
    document.getElementById("settingsUptime").textContent = DD.formatUptime(status.uptime_seconds);
    document.getElementById("settingsUsed").textContent = DD.formatBytes(status.used_bytes);
    document.getElementById("settingsFree").textContent = DD.formatBytes(status.disk_free_bytes);
    document.getElementById("settingsTrash").textContent = `${status.trash_count} items (${DD.formatBytes(status.trash_bytes)})`;
    document.getElementById("settingsCounts").textContent = `${status.file_count} files / ${status.folder_count} folders`;

    const settings = await DD.api("GET", "/api/settings");
    const select = document.getElementById("defaultViewSelect");
    select.value = settings.default_view || "grid";
  } catch (err) {
    DD.toast(err.message, "error");
  }
}

/* ---------------------------------------------------------------------
   Header status + harbor gauge polling
   --------------------------------------------------------------------- */
async function pollStatus() {
  try {
    const status = await DD.api("GET", "/api/status");
    document.getElementById("statusDot").className = "status-dot is-online";
    document.getElementById("statusLabel").textContent = "Online";

    const used = status.used_bytes;
    const disk = status.disk_total_bytes || (used + status.disk_free_bytes) || 1;
    const pct = Math.min(100, Math.round((used / disk) * 100));
    const circumference = 100.5;
    document.getElementById("gaugeFill").style.strokeDashoffset = String(circumference * (1 - pct / 100));
    document.getElementById("gaugeFill").style.stroke = pct > 90 ? "var(--accent-coral)" : pct > 70 ? "var(--accent-amber)" : "var(--accent-teal)";
    document.getElementById("gaugePercent").textContent = `${pct}%`;
    document.getElementById("storageUsedText").textContent = DD.formatBytes(used);
    document.getElementById("storageTotalText").textContent = DD.formatBytes(disk);
    document.getElementById("sidebarStorageFill").style.width = `${pct}%`;
    document.getElementById("sidebarStorageDetail").textContent = `${DD.formatBytes(used)} of ${DD.formatBytes(disk)}`;

    if (DD.state.view === "dashboard") {
      document.getElementById("statFileCount").textContent = status.file_count;
      document.getElementById("statFolderCount").textContent = status.folder_count;
      document.getElementById("statStorageUsed").textContent = DD.formatBytes(status.used_bytes);
      document.getElementById("statTrashCount").textContent = status.trash_count;
    }
  } catch (err) {
    document.getElementById("statusDot").className = "status-dot is-offline";
    document.getElementById("statusLabel").textContent = "Offline";
  }
}

/* ---------------------------------------------------------------------
   Misc helpers shared across scripts
   --------------------------------------------------------------------- */
function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str == null ? "" : String(str);
  return div.innerHTML;
}
window.escapeHtml = escapeHtml;

/* ---------------------------------------------------------------------
   Init
   --------------------------------------------------------------------- */
document.addEventListener("DOMContentLoaded", () => {
  DD.applyIcons();

  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => {
      setActiveView(btn.dataset.view);
      closeSidebar(); // on mobile, picking a view should get the menu out of the way
    });
  });
  document.getElementById("settingsBtn").addEventListener("click", () => setActiveView("settings"));

  const sidebarEl = document.querySelector(".sidebar");
  const sidebarOverlay = document.getElementById("sidebarOverlay");
  function openSidebar() {
    sidebarEl.classList.add("is-open");
    sidebarOverlay.hidden = false;
    sidebarOverlay.classList.add("is-open");
  }
  function closeSidebar() {
    sidebarEl.classList.remove("is-open");
    sidebarOverlay.classList.remove("is-open");
    sidebarOverlay.hidden = true;
  }
  document.getElementById("menuToggleBtn").addEventListener("click", () => {
    sidebarEl.classList.contains("is-open") ? closeSidebar() : openSidebar();
  });
  sidebarOverlay.addEventListener("click", closeSidebar);

  document.querySelectorAll("[data-close-modal]").forEach((btn) => {
    btn.addEventListener("click", DD.closeModal);
  });
  document.getElementById("modalBackdrop").addEventListener("click", (e) => {
    if (e.target.id === "modalBackdrop") DD.closeModal();
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") { DD.closeModal(); DD.hideContextMenu(); closeSidebar(); }
  });

  document.getElementById("defaultViewSelect").addEventListener("change", async (e) => {
    try {
      await DD.api("POST", "/api/settings", { default_view: e.target.value });
      DD.toast("Preference saved", "success");
    } catch (err) {
      DD.toast(err.message, "error");
    }
  });

  document.getElementById("collapseUploadPanel").addEventListener("click", () => {
    document.getElementById("uploadPanel").hidden = true;
  });

  pollStatus();
  setInterval(pollStatus, 5000);
  setActiveView("dashboard");
});
