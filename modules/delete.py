"""
DataDocks - modules/delete.py
--------------------------------
Deletes are soft by default (moved to Trash) so an accidental click
never destroys data outright. Permanent removal only happens through
the explicit /permanent or /trash/empty endpoints, which is what the
Trash view's "Delete forever" and "Empty Trash" buttons call.
"""

from __future__ import annotations

from fastapi import APIRouter

from modules.files import (
    soft_delete_file, restore_file, permanent_delete_file, load_metadata,
)

router = APIRouter(prefix="/api", tags=["delete"])


@router.delete("/delete/{file_id}")
def api_delete_file(file_id: str):
    """Soft delete - moves the file into Trash."""
    return soft_delete_file(file_id)


@router.post("/restore/{file_id}")
def api_restore_file(file_id: str):
    return restore_file(file_id)


@router.delete("/permanent/{file_id}")
def api_permanent_delete(file_id: str):
    permanent_delete_file(file_id)
    return {"deleted": file_id}


@router.post("/trash/empty")
def api_empty_trash():
    db = load_metadata()
    trashed_ids = [fid for fid, f in db["files"].items() if f["trashed"]]
    for fid in trashed_ids:
        permanent_delete_file(fid)
    return {"deleted": trashed_ids, "count": len(trashed_ids)}
