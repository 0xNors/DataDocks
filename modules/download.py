"""
DataDocks - modules/download.py
----------------------------------
Serves a file as a forced download (Content-Disposition: attachment)
using its original display name, while the file is actually read from
its server-generated storage path on disk. Only file_ids that exist in
metadata.json can ever be resolved to a path, so there is no way to
request an arbitrary filesystem path through this endpoint.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from modules.files import get_file, storage_path_for, touch_accessed

router = APIRouter(prefix="/api", tags=["download"])


@router.get("/download/{file_id}")
def api_download_file(file_id: str):
    record = get_file(file_id)
    path = storage_path_for(record["id"], record["extension"])
    if not path.exists():
        raise HTTPException(status_code=404, detail="File missing on disk")

    touch_accessed(file_id)
    return FileResponse(
        path=path,
        filename=record["filename"],
        media_type=record["mime"],
    )
