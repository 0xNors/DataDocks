"""
DataDocks - modules/folders.py
---------------------------------
Folders are a logical tree stored in metadata.json (see modules/files.py
for the storage-model note). Deleting a folder soft-deletes it and every
file/subfolder inside it, mirroring how the Trash works for files, so
nothing here silently orphans data.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from modules.files import (
    _LOCK, load_metadata, save_metadata, generate_id, now_iso, sanitize_filename,
)

router = APIRouter(prefix="/api", tags=["folders"])


def _folder_children(db: dict, folder_id: str) -> list[str]:
    return [fid for fid, f in db["folders"].items() if f["parent_id"] == folder_id]


def create_folder(name: str, parent_id: str | None) -> dict:
    with _LOCK:
        db = load_metadata()
        if parent_id is not None and parent_id not in db["folders"]:
            raise HTTPException(status_code=404, detail="Parent folder not found")
        record = {
            "id": generate_id(),
            "name": sanitize_filename(name) or "New Folder",
            "parent_id": parent_id,
            "created_at": now_iso(),
            "modified_at": now_iso(),
            "trashed": False,
            "trashed_at": None,
        }
        db["folders"][record["id"]] = record
        save_metadata(db)
        return record


def rename_folder(folder_id: str, new_name: str) -> dict:
    with _LOCK:
        db = load_metadata()
        folder = db["folders"].get(folder_id)
        if not folder:
            raise HTTPException(status_code=404, detail="Folder not found")
        folder["name"] = sanitize_filename(new_name) or folder["name"]
        folder["modified_at"] = now_iso()
        save_metadata(db)
        return folder


def _cascade_trash(db: dict, folder_id: str, trashed: bool) -> None:
    ts = now_iso() if trashed else None
    for f in db["files"].values():
        if f["folder_id"] == folder_id:
            f["trashed"] = trashed
            f["trashed_at"] = ts
    for fid in _folder_children(db, folder_id):
        db["folders"][fid]["trashed"] = trashed
        db["folders"][fid]["trashed_at"] = ts
        _cascade_trash(db, fid, trashed)


def delete_folder(folder_id: str) -> dict:
    with _LOCK:
        db = load_metadata()
        folder = db["folders"].get(folder_id)
        if not folder:
            raise HTTPException(status_code=404, detail="Folder not found")
        folder["trashed"] = True
        folder["trashed_at"] = now_iso()
        _cascade_trash(db, folder_id, True)
        save_metadata(db)
        return folder


def restore_folder(folder_id: str) -> dict:
    with _LOCK:
        db = load_metadata()
        folder = db["folders"].get(folder_id)
        if not folder:
            raise HTTPException(status_code=404, detail="Folder not found")
        folder["trashed"] = False
        folder["trashed_at"] = None
        _cascade_trash(db, folder_id, False)
        save_metadata(db)
        return folder


def list_folders(parent_id: str | None = "__any__") -> list[dict]:
    db = load_metadata()
    items = [f for f in db["folders"].values() if not f["trashed"]]
    if parent_id != "__any__":
        items = [f for f in items if f["parent_id"] == parent_id]
    items.sort(key=lambda f: f["name"].lower())
    return items


def folder_path(folder_id: str | None) -> list[dict]:
    """Breadcrumb trail from root down to folder_id (inclusive)."""
    db = load_metadata()
    trail = []
    current = folder_id
    while current is not None:
        folder = db["folders"].get(current)
        if not folder:
            break
        trail.append({"id": folder["id"], "name": folder["name"]})
        current = folder["parent_id"]
    return list(reversed(trail))


# ----------------------------------------------------------------------
# API endpoints
# ----------------------------------------------------------------------
@router.post("/folder")
def api_create_folder(payload: dict):
    name = payload.get("name", "").strip()
    if not name:
        raise HTTPException(status_code=400, detail="Folder name is required")
    return create_folder(name, payload.get("parent_id"))


@router.get("/folders")
def api_list_folders(parent_id: str | None = None):
    # No parent_id (or empty string) in the query means "root level".
    return {"folders": list_folders(parent_id or None)}


@router.get("/folders/all")
def api_list_all_folders():
    return {"folders": list_folders("__any__")}


@router.get("/folder/{folder_id}/path")
def api_folder_path(folder_id: str):
    return {"path": folder_path(folder_id)}


@router.patch("/folder/{folder_id}")
def api_rename_folder(folder_id: str, payload: dict):
    new_name = payload.get("name", "").strip()
    if not new_name:
        raise HTTPException(status_code=400, detail="New name is required")
    return rename_folder(folder_id, new_name)


@router.delete("/folder/{folder_id}")
def api_delete_folder(folder_id: str):
    return delete_folder(folder_id)


@router.post("/folder/{folder_id}/restore")
def api_restore_folder(folder_id: str):
    return restore_folder(folder_id)
