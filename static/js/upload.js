/*
 * DataDocks - static/js/upload.js
 * -----------------------------------
 * Drives the upload queue: file picker + drag-and-drop intake, then one
 * direct multipart request per file (no chunking - see modules/upload.py
 * for why). Multiple files fire off in parallel, each with a real
 * progress bar, speed, and ETA from the browser's native XHR upload
 * progress events. Files can be cancelled mid-flight (XHR abort) or
 * cleared once finished; there's no pause/resume since a single-request
 * stream has no byte offset to resume from - stopping and cancelling are
 * the same action here.
 */

window.DD = window.DD || {};

DD.uploader = (function () {
  const queue = []; // { clientId, file, folderId, xhr, status, uploadedBytes, speed, lastTick, lastBytes, error }
  let clientIdSeq = 0;

  // Running every selected file at once sounds faster but usually isn't -
  // several multi-gigabyte files competing for the same disk and network
  // at the same time slow each other down more than they gain from
  // parallelism. Capping it keeps a handful moving concurrently (still
  // faster than one at a time) while the rest wait their turn and start
  // automatically as a slot frees up.
  const MAX_CONCURRENT_UPLOADS = 3;

  function panel() { return document.getElementById("uploadPanel"); }
  function list() { return document.getElementById("uploadPanelList"); }

  function enqueue(files, folderId) {
    const arr = Array.from(files);
    if (arr.length === 0) return;
    arr.forEach((file) => {
      const item = {
        clientId: `u${++clientIdSeq}`,
        file,
        folderId: folderId || null,
        xhr: null,
        status: "waiting",       // waiting | uploading | completed | failed | cancelled
        uploadedBytes: 0,
        speed: 0,
        lastTick: Date.now(),
        lastBytes: 0,
        error: null,
      };
      queue.push(item);
    });
    panel().hidden = false;
    renderQueue();
    scheduleNext();
  }

  function scheduleNext() {
    const active = queue.filter((i) => i.status === "uploading").length;
    const waiting = queue.filter((i) => i.status === "waiting");
    const slots = MAX_CONCURRENT_UPLOADS - active;
    waiting.slice(0, Math.max(0, slots)).forEach(startItem);
  }

  function startItem(item) {
    item.status = "uploading";
    item.lastTick = Date.now();
    renderQueue();

    const params = new URLSearchParams({ filename: item.file.name });
    if (item.folderId) params.set("folder_id", item.folderId);

    const xhr = new XMLHttpRequest();
    item.xhr = xhr;
    xhr.open("POST", `/api/upload?${params.toString()}`);
    xhr.setRequestHeader("Content-Type", "application/octet-stream");

    xhr.upload.addEventListener("progress", (e) => {
      if (!e.lengthComputable) return;
      item.uploadedBytes = e.loaded;
      tickSpeed(item);
      renderQueue();
    });

    xhr.addEventListener("load", () => {
      if (xhr.status >= 200 && xhr.status < 300) {
        item.status = "completed";
        item.uploadedBytes = item.file.size;
        renderQueue();
        DD.toast(`${item.file.name} uploaded`, "success");
        if (DD.explorer) DD.explorer.refresh();
      } else {
        let detail = `Upload failed (${xhr.status})`;
        try { detail = JSON.parse(xhr.responseText).detail || detail; } catch (e) { /* ignore */ }
        item.status = "failed";
        item.error = detail;
        renderQueue();
      }
      scheduleNext();
    });

    xhr.addEventListener("error", () => {
      item.status = "failed";
      item.error = "Network error";
      renderQueue();
      scheduleNext();
    });

    xhr.addEventListener("abort", () => {
      item.status = "cancelled";
      renderQueue();
      scheduleNext();
    });

    xhr.send(item.file);
  }

  function tickSpeed(item) {
    const now = Date.now();
    const dt = (now - item.lastTick) / 1000;
    if (dt >= 0.4) {
      const db = item.uploadedBytes - item.lastBytes;
      item.speed = db / dt;
      item.lastTick = now;
      item.lastBytes = item.uploadedBytes;
    }
  }

  function stopItem(item) {
    if (item.xhr && item.status === "uploading") {
      item.xhr.abort(); // fires the "abort" listener above, which sets status + reschedules
    } else {
      item.status = "cancelled";
      renderQueue();
      scheduleNext();
    }
  }

  function removeItem(item) {
    const idx = queue.indexOf(item);
    if (idx !== -1) queue.splice(idx, 1);
    renderQueue();
    scheduleNext();
  }

  function cancelAll() {
    queue.filter((i) => i.status === "uploading" || i.status === "waiting").forEach(stopItem);
  }

  function clearFinished() {
    for (let i = queue.length - 1; i >= 0; i--) {
      if (["completed", "cancelled", "failed"].includes(queue[i].status)) queue.splice(i, 1);
    }
    renderQueue();
  }

  function statusLabel(item) {
    switch (item.status) {
      case "waiting": return "Waiting…";
      case "uploading": return `${DD.formatBytes(item.speed)}/s`;
      case "completed": return "Completed";
      case "failed": return item.error ? `Failed - ${item.error}` : "Failed";
      case "cancelled": return "Cancelled";
      default: return "";
    }
  }

  function etaLabel(item) {
    if (item.status !== "uploading" || item.speed <= 0) return "";
    const remaining = item.file.size - item.uploadedBytes;
    const secs = Math.round(remaining / item.speed);
    if (secs < 60) return `${secs}s left`;
    return `${Math.round(secs / 60)}m left`;
  }

  function renderQueue() {
    const el = list();
    if (!el) return;
    if (queue.length === 0) { panel().hidden = true; return; }
    panel().hidden = false;

    el.innerHTML = queue.map((item) => {
      const pct = item.file.size ? Math.round((item.uploadedBytes / item.file.size) * 100) : 0;
      const controls = [];
      if (item.status === "uploading" || item.status === "waiting") controls.push({ icon: "stop", action: "stop" });
      if (["completed", "failed", "cancelled"].includes(item.status)) controls.push({ icon: "close", action: "remove" });

      return `
        <div class="upload-row is-${item.status}" data-client-id="${item.clientId}">
          <div class="upload-row-top">
            <span class="upload-row-name">${escapeHtml(item.file.name)}</span>
            <span class="upload-row-size">${DD.formatBytes(item.file.size)}</span>
          </div>
          <div class="upload-row-track"><div class="upload-row-fill" style="width:${pct}%"></div></div>
          <div class="upload-row-bottom">
            <span>${pct}% · ${statusLabel(item)} ${etaLabel(item)}</span>
            <span class="upload-row-controls">
              ${controls.map((c) => `<button data-icon="${c.icon}" data-action="${c.action}" aria-label="${c.action}"></button>`).join("")}
            </span>
          </div>
        </div>`;
    }).join("");

    DD.applyIcons(el);
    el.querySelectorAll(".upload-row").forEach((row) => {
      const item = queue.find((i) => i.clientId === row.dataset.clientId);
      row.querySelectorAll("[data-action]").forEach((btn) => {
        btn.addEventListener("click", () => {
          if (btn.dataset.action === "stop") stopItem(item);
          if (btn.dataset.action === "remove") removeItem(item);
        });
      });
    });
  }

  /* ------------------------- Wiring ------------------------- */
  function wire() {
    const filePicker = document.getElementById("filePicker");
    document.getElementById("uploadBtn").addEventListener("click", () => filePicker.click());
    filePicker.addEventListener("change", () => {
      enqueue(filePicker.files, DD.state.view === "files" ? DD.state.folderId : null);
      filePicker.value = "";
    });

    const cancelAllBtn = document.getElementById("cancelAllBtn");
    if (cancelAllBtn) cancelAllBtn.addEventListener("click", cancelAll);
    document.getElementById("clearFinishedBtn").addEventListener("click", clearFinished);

    let dragCounter = 0;
    const overlay = document.getElementById("dropOverlay");
    function hasFiles(e) {
      return e.dataTransfer && Array.from(e.dataTransfer.types || []).includes("Files");
    }
    function hideOverlay() {
      dragCounter = 0;
      overlay.hidden = true;
    }
    window.addEventListener("dragenter", (e) => {
      if (!hasFiles(e)) return;
      e.preventDefault();
      dragCounter += 1;
      overlay.hidden = false;
    });
    window.addEventListener("dragover", (e) => {
      if (hasFiles(e)) e.preventDefault();
    });
    window.addEventListener("dragleave", (e) => {
      if (!hasFiles(e)) return;
      e.preventDefault();
      dragCounter = Math.max(0, dragCounter - 1);
      if (dragCounter === 0) overlay.hidden = true;
    });
    window.addEventListener("drop", (e) => {
      if (hasFiles(e)) e.preventDefault();
      hideOverlay();
      if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length) {
        enqueue(e.dataTransfer.files, DD.state.view === "files" ? DD.state.folderId : null);
      }
    });
    window.addEventListener("dragend", hideOverlay);
    window.addEventListener("blur", hideOverlay);
    document.addEventListener("visibilitychange", () => { if (document.hidden) hideOverlay(); });
  }

  document.addEventListener("DOMContentLoaded", wire);

  return { enqueue };
})();
