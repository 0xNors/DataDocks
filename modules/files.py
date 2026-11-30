"""
DataDocks - modules/files.py
------------------------------
This module is the data-access layer for the whole app. Every other
module (upload, download, preview, delete, folders, search) reads and
writes file/folder records through the functions defined here instead
of touching database/metadata.json directly. That keeps metadata.json
consistent and gives us one place to guard against corruption with a
lock.

It also exposes the general-purpose file endpoints: listing, single
record lookup, rename, move, copy, favorite toggle, and server status.

Storage model
-------------
Files are stored FLAT on disk as uploads/<file_id>.<ext> using a
server-generated id. "Folders" are a purely logical/metadata concept
(a tree of folder records that files point to via folder_id) rather
than real nested directories. This means user-supplied names never
touch a filesystem path, which removes path traversal as an attack
surface entirely, and makes rename/move instantaneous (metadata-only).
"""

from __future__ import annotations

import json
import re
import shutil
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, HTTPException

import config
from modules.file_types import get_file_type

router = APIRouter(prefix="/api", tags=["files"])

_LOCK = threading.RLock()
_SERVER_START = time.time()


# ----------------------------------------------------------------------
# Low level metadata persistence
# ----------------------------------------------------------------------
def _empty_db() -> dict:
    return {"files": {}, "folders": {}, "settings": {"default_view": config.DEFAULT_VIEW}}


def load_metadata() -> dict:
    with _LOCK:
        if not config.METADATA_PATH.exists():
            save_metadata(_empty_db())
        try:
            with open(config.METADATA_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, OSError):
            data = _empty_db()
            save_metadata(data)
        data.setdefault("files", {})
        data.setdefault("folders", {})
        data.setdefault("settings", {"default_view": config.DEFAULT_VIEW})
        return data


def save_metadata(data: dict) -> None:
    with _LOCK:
        tmp_path = config.METADATA_PATH.with_suffix(".json.tmp")
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        tmp_path.replace(config.METADATA_PATH)


def generate_id() -> str:
    return uuid.uuid4().hex


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ----------------------------------------------------------------------
# Sanitization / storage path helpers
# ----------------------------------------------------------------------
def sanitize_filename(name: str) -> str:
    """
    Clean a user-supplied display name. This name is stored in metadata
    ONLY and is never used to build a filesystem path, but we still
    strip directory separators, control characters and header-breaking
    characters so it is always safe to echo back in JSON, HTML and the
    Content-Disposition download header.
    """
    name = Path(name).name  # drop any directory component
    name = "".join(ch for ch in name if ch not in config.FORBIDDEN_NAME_CHARS and ord(ch) >= 32)
    name = name.strip().strip(".")
    if not name:
        name = "untitled"
    return name[: config.MAX_FILENAME_LENGTH]


def split_extension(filename: str) -> tuple[str, str]:
    if "." in filename:
        base, ext = filename.rsplit(".", 1)
        ext = re.sub(r"[^a-zA-Z0-9]", "", ext).lower()
        return base, ext
    return filename, ""


def storage_path_for(file_id: str, extension: str) -> Path:
    suffix = f".{extension}" if extension else ""
    return config.UPLOAD_DIR / f"{file_id}{suffix}"


# ----------------------------------------------------------------------
# File record CRUD
# ----------------------------------------------------------------------
def create_file_record(original_name: str, size: int, extension: str,
                        folder_id: str | None, storage_name: str) -> dict:
    type_info = get_file_type(extension)
    record = {
        "id": generate_id(),
        "filename": sanitize_filename(original_name),
        "storage_name": storage_name,
        "folder_id": folder_id,
        "size": size,
        "extension": extension,
        "category": type_info["category"],
        "mime": type_info["mime"],
        "preview_supported": type_info["preview"],
        "icon": type_info["icon"],
        "uploaded_at": now_iso(),
        "modified_at": now_iso(),
        "accessed_at": now_iso(),
        "owner": config.OWNER_NAME,
        "favorite": False,
        "trashed": False,
        "trashed_at": None,
    }
    with _LOCK:
        db = load_metadata()
        db["files"][record["id"]] = record
        save_metadata(db)
    return record


def get_file(file_id: str) -> dict:
    db = load_metadata()
    record = db["files"].get(file_id)
    if not record:
        raise HTTPException(status_code=404, detail="File not found")
    return record


def update_file(file_id: str, **fields) -> dict:
    with _LOCK:
        db = load_metadata()
        record = db["files"].get(file_id)
        if not record:
            raise HTTPException(status_code=404, detail="File not found")
        record.update(fields)
        record["modified_at"] = now_iso()
        save_metadata(db)
        return record


def touch_accessed(file_id: str) -> None:
    with _LOCK:
        db = load_metadata()
        record = db["files"].get(file_id)
        if record:
            record["accessed_at"] = now_iso()
            save_metadata(db)


def list_files(folder_id: str | None = "__any__", category: str | None = None,
               view: str = "all", query: str | None = None) -> list[dict]:
    """
    view: all | favorites | recent | trash
    folder_id "__any__" means "don't filter by folder" (used by
    favorites/recent/trash/search views which span all folders).
    """
    db = load_metadata()
    items = list(db["files"].values())

    if view == "trash":
        items = [f for f in items if f["trashed"]]
    else:
        items = [f for f in items if not f["trashed"]]

    if view == "favorites":
        items = [f for f in items if f["favorite"]]

    if folder_id != "__any__":
        items = [f for f in items if f["folder_id"] == folder_id]

    if category:
        items = [f for f in items if f["category"] == category]

    if query:
        q = query.lower()
        items = [f for f in items if q in f["filename"].lower()
                 or q in f["extension"].lower() or q in f["category"].lower()]

    if view == "recent":
        items.sort(key=lambda f: f["accessed_at"], reverse=True)
        items = items[:50]
    else:
        items.sort(key=lambda f: (f["category"] != "other", f["filename"].lower()))

    return items


def soft_delete_file(file_id: str) -> dict:
    return update_file(file_id, trashed=True, trashed_at=now_iso())


def restore_file(file_id: str) -> dict:
    return update_file(file_id, trashed=False, trashed_at=None)


def permanent_delete_file(file_id: str) -> None:
    with _LOCK:
        db = load_metadata()
        record = db["files"].pop(file_id, None)
        if not record:
            raise HTTPException(status_code=404, detail="File not found")
        save_metadata(db)
    path = storage_path_for(record["id"], record["extension"])
    if path.exists():
        path.unlink()


def rename_file(file_id: str, new_name: str) -> dict:
    return update_file(file_id, filename=sanitize_filename(new_name))


def move_file(file_id: str, folder_id: str | None) -> dict:
    return update_file(file_id, folder_id=folder_id)


def toggle_favorite(file_id: str) -> dict:
    record = get_file(file_id)
    return update_file(file_id, favorite=not record["favorite"])


def copy_file(file_id: str) -> dict:
    original = get_file(file_id)
    src = storage_path_for(original["id"], original["extension"])
    if not src.exists():
        raise HTTPException(status_code=404, detail="Source file missing on disk")

    new_id = generate_id()
    dst = storage_path_for(new_id, original["extension"])
    shutil.copyfile(src, dst)

    copy_name = original["filename"]
    base, ext = split_extension(copy_name)
    copy_name = f"{base} (copy)" + (f".{ext}" if ext else "")

    with _LOCK:
        db = load_metadata()
        record = dict(original)
        record["id"] = new_id
        record["filename"] = sanitize_filename(copy_name)
        record["favorite"] = False
        record["uploaded_at"] = now_iso()
        record["modified_at"] = now_iso()
        record["accessed_at"] = now_iso()
        db["files"][new_id] = record
        save_metadata(db)
    return record


# ----------------------------------------------------------------------
# Storage stats
# ----------------------------------------------------------------------
def compute_storage_stats() -> dict:
    db = load_metadata()
    active = [f for f in db["files"].values() if not f["trashed"]]
    trashed = [f for f in db["files"].values() if f["trashed"]]
    used_bytes = sum(f["size"] for f in active)
    trash_bytes = sum(f["size"] for f in trashed)

    try:
        disk_total, _disk_used, disk_free = shutil.disk_usage(config.UPLOAD_DIR)
    except OSError:
        disk_total = disk_free = 0

    return {
        "file_count": len(active),
        "trash_count": len(trashed),
        "folder_count": len([fo for fo in db["folders"].values() if not fo.get("trashed")]),
        "used_bytes": used_bytes,
        "trash_bytes": trash_bytes,
        "disk_total_bytes": disk_total,
        "disk_free_bytes": disk_free,
    }


# ----------------------------------------------------------------------
# API endpoints
# ----------------------------------------------------------------------
@router.get("/files")
def api_list_files(folder_id: str | None = None, category: str | None = None,
                    view: str = "all", q: str | None = None):
    fid = "__any__" if (view in ("favorites", "recent", "trash") or folder_id is None) else folder_id
    if view == "all" and folder_id is not None:
        fid = folder_id
    return {"files": list_files(folder_id=fid, category=category, view=view, query=q)}


@router.get("/file/{file_id}")
def api_get_file(file_id: str):
    return get_file(file_id)


@router.patch("/rename/{file_id}")
def api_rename_file(file_id: str, payload: dict):
    new_name = payload.get("name", "").strip()
    if not new_name:
        raise HTTPException(status_code=400, detail="New name is required")
    return rename_file(file_id, new_name)


@router.post("/move/{file_id}")
def api_move_file(file_id: str, payload: dict):
    folder_id = payload.get("folder_id")
    if folder_id is not None:
        db = load_metadata()
        if folder_id not in db["folders"]:
            raise HTTPException(status_code=404, detail="Target folder not found")
    return move_file(file_id, folder_id)


@router.post("/copy/{file_id}")
def api_copy_file(file_id: str):
    return copy_file(file_id)


@router.post("/favorite/{file_id}")
def api_toggle_favorite(file_id: str):
    return toggle_favorite(file_id)


@router.get("/status")
def api_status():
    stats = compute_storage_stats()
    return {
        "server_name": config.SERVER_NAME,
        "version": config.SERVER_VERSION,
        "owner": config.OWNER_NAME,
        "uptime_seconds": int(time.time() - _SERVER_START),
        **stats,
    }


@router.get("/settings")
def api_get_settings():
    return load_metadata()["settings"]


@router.post("/settings")
def api_update_settings(payload: dict):
    with _LOCK:
        db = load_metadata()
        db["settings"].update(payload)
        save_metadata(db)
        return db["settings"]
