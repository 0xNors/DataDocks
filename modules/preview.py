"""
DataDocks - modules/preview.py
---------------------------------
Two endpoints power the preview panel:

GET /api/preview/{file_id}
    Streams the file inline (Content-Disposition: inline) with its real
    MIME type so the browser's native viewers take over: <img>, <video>,
    <audio>, or the PDF viewer via an <iframe>/<embed>.

GET /api/preview/{file_id}/text
    Returns raw text content as JSON for text/code files, capped at
    TEXT_PREVIEW_MAX_BYTES, so the frontend can run its lightweight
    built-in syntax highlighter over it without a network round trip
    per keystroke.

Anything without preview support in file_types.py gets a clean 415 the
frontend turns into "This file cannot be previewed" with Download /
Open externally actions.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

import config
from modules.files import get_file, storage_path_for, touch_accessed
from modules.file_types import is_text_previewable

router = APIRouter(prefix="/api", tags=["preview"])


@router.get("/preview/{file_id}")
def api_preview_file(file_id: str):
    record = get_file(file_id)
    if not record["preview_supported"]:
        raise HTTPException(status_code=415, detail="This file type cannot be previewed")

    path = storage_path_for(record["id"], record["extension"])
    if not path.exists():
        raise HTTPException(status_code=404, detail="File missing on disk")

    touch_accessed(file_id)
    return FileResponse(
        path=path,
        media_type=record["mime"],
        headers={"Content-Disposition": f'inline; filename="{record["filename"]}"'},
    )


@router.get("/preview/{file_id}/text")
def api_preview_text(file_id: str):
    record = get_file(file_id)
    if not is_text_previewable(record["extension"]):
        raise HTTPException(status_code=415, detail="Not a text/code file")

    path = storage_path_for(record["id"], record["extension"])
    if not path.exists():
        raise HTTPException(status_code=404, detail="File missing on disk")
    if record["size"] > config.TEXT_PREVIEW_MAX_BYTES:
        raise HTTPException(status_code=413, detail="File is too large to preview inline")

    touch_accessed(file_id)
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("latin-1", errors="replace")

    return {"filename": record["filename"], "extension": record["extension"], "content": text}
