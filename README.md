# DataDocks

A self-hosted personal cloud storage server — your own Google Drive / Nextcloud,
running on your own machine, with a modern glassmorphism dashboard.

**Author:** 0xNors

---

## Quick start

```bash
cd DataDocks
pip install -r requirements.txt
python server.py
```

Then open **http://localhost:8000** in your browser. That's it — no database
server, no build step, no account to create.

To reach it from other devices on your home network, use your machine's LAN
IP instead of `localhost` (e.g. `http://192.168.1.20:8000`) — the server
already listens on `0.0.0.0` so this works out of the box.

## Run it automatically every time Windows starts

1. **`start_datadocks.bat`** — launches the server and automatically restarts
   it if the Python process ever crashes. Double-click it any time you want
   to run DataDocks in a visible console window.
2. **`install_startup.ps1`** — right-click → *Run with PowerShell* to register
   DataDocks as a Windows scheduled task that starts silently (no console
   window) whenever you log in. Run it again with `-Uninstall` to remove it.

## What's included

- Upload, download, preview, rename, move, copy, delete, search, and organize
  files into folders
- Drag-and-drop **and** file-picker uploads, with a real upload queue:
  live progress bar, speed, and ETA per file (from the browser's native
  upload progress events), several files uploading in parallel, and a
  stop/cancel control - kept deliberately simple (a single direct stream
  per file, no chunking) so multi-file uploads are fast rather than
  getting stuck behind a queue of small chunk requests
- Soft-delete Trash with restore and permanent delete, Favorites, and a
  Recent Files view based on real access timestamps
- In-browser preview for images, video, audio, and PDFs (native browser
  viewers) and a built-in lightweight syntax highlighter for text/code —
  no external services or API keys involved
- Grid and list views, instant search across filename/extension/category/folder
- A dashboard with live storage stats and a category breakdown
- Support for ~130 common file extensions across documents, office files,
  images, video, audio, archives, code, databases, config files, system
  files, VM images, design files, security artifacts, and fonts — and any
  extension **not** on that list still uploads, downloads, renames, and
  deletes normally with a generic icon (nothing is blocked)

## Project structure

```
DataDocks/
├── server.py              FastAPI app - mounts routers, serves the dashboard
├── config.py               All paths, limits, and constants in one place
├── requirements.txt
├── start_datadocks.bat     Windows launcher with auto-restart
├── install_startup.ps1     Registers DataDocks to start at Windows login
├── run_hidden.vbs          Helper so the scheduled task has no console window
│
├── database/
│   └── metadata.json       File/folder records (see "How storage works")
│
├── uploads/                 Physical file storage (flat, server-named)
│
├── modules/
│   ├── file_types.py        Extension -> category/MIME/icon/preview database
│   ├── files.py              Metadata layer + list/rename/move/copy/favorite API
│   ├── folders.py            Folder tree (create/rename/delete/list/breadcrumb)
│   ├── upload.py              Direct single-request upload endpoint
│   ├── download.py            Forced-download endpoint
│   ├── preview.py             Inline media preview + raw text/code endpoint
│   ├── delete.py               Soft delete, restore, permanent delete, empty trash
│   └── search.py                Instant search across files and folders
│
├── templates/
│   ├── base.html
│   └── index.html            The whole dashboard UI (single page)
│
└── static/
    ├── css/style.css          "Harbor" theme - dark glassmorphism, teal accent
    └── js/
        ├── dashboard.js        Shared state, API helper, toasts/modals/menus, routing
        ├── explorer.js          File/folder rendering, search, CRUD actions, preview
        └── upload.js             Upload queue - parallel direct uploads, progress/speed/ETA, cancel
```

## How storage works

Files are stored **flat** on disk as `uploads/<server-generated-id>.<ext>`.
"Folders" are a logical tree kept in `database/metadata.json` — files just
point at a `folder_id`. This is a deliberate choice, not a shortcut:

- **Security**: a user-supplied filename or folder name never becomes part
  of a filesystem path, so path traversal isn't something the file API can
  be tricked into. Every file access goes through `/api/...` and is
  resolved via metadata — `uploads/` is never mounted as a static directory.
- **Simplicity**: rename and move are instant metadata edits, not disk I/O.
- This matches the brief's own description of the storage layer:
  *"Local filesystem storage, metadata-based file management."*

Only `config.py`, `server.py`, and `database/metadata.json` are treated as
protected server files — nothing about normal uploads is restricted, no
matter the extension.

## API reference

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/files` | List files (`folder_id`, `category`, `view`, `q` filters) |
| GET | `/api/file/{id}` | Single file record |
| PATCH | `/api/rename/{id}` | Rename a file |
| POST | `/api/move/{id}` | Move a file to another folder |
| POST | `/api/copy/{id}` | Duplicate a file |
| POST | `/api/favorite/{id}` | Toggle favorite |
| GET / DELETE | `/api/download/{id}`, `/api/delete/{id}` | Download, soft-delete |
| POST | `/api/restore/{id}` | Restore from Trash |
| DELETE | `/api/permanent/{id}` | Delete forever |
| POST | `/api/trash/empty` | Empty Trash |
| GET | `/api/preview/{id}`, `/api/preview/{id}/text` | Inline preview, raw text |
| POST | `/api/upload` | Direct single-request file upload |
| POST/GET/PATCH/DELETE | `/api/folder`, `/api/folders`, `/api/folder/{id}` | Folder CRUD |
| GET | `/api/search?q=` | Search files + folders |
| GET | `/api/status` | Server status, uptime, storage stats |
| GET/POST | `/api/settings` | Read/update saved preferences |

## Extending it further

The architecture leaves room for everything in the brief's "future ready"
list without a rewrite: `owner` is already on every file record (ready for
multi-user auth), and the metadata layer is a single JSON file today but
is intentionally isolated behind `modules/files.py` so it could move to
SQLite/Postgres later without touching any route.
