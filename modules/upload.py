"""
DataDocks - modules/upload.py
--------------------------------
Uploads stream the raw request body straight to disk - no multipart
parsing, no intermediate temp-file spooling. That matters for real
throughput: FastAPI's usual `UploadFile` machinery buffers the incoming
multipart body to a temp file as it's parsed, then hands it to your code
to copy AGAIN to the final destination - roughly doubling disk I/O per
upload and spending CPU on multipart boundary parsing. Sending the file
as a raw binary body (with the filename/folder passed as query
parameters instead of form fields) skips both costs entirely.

Writes are batched in an in-memory buffer and dispatched to a thread
pool a handful of megabytes at a time - large enough that thread-pool
scheduling overhead is negligible, small enough to bound memory use,
and non-blocking so a slow disk write never stalls other requests
(including other files uploading at the same time) from being received.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request
from starlette.concurrency import run_in_threadpool

import config
from modules.files import (
    create_file_record, sanitize_filename, split_extension,
    storage_path_for, load_metadata, save_metadata, update_file,
)

router = APIRouter(prefix="/api/upload", tags=["upload"])

WRITE_BUFFER_BYTES = 8 * 1024 * 1024  # flush to disk every 8 MB received


@router.post("")
async def api_upload(request: Request, filename: str, folder_id: str | None = None):
    if folder_id:
        db = load_metadata()
        if folder_id not in db["folders"]:
            raise HTTPException(status_code=404, detail="Target folder not found")

    original_name = sanitize_filename(filename)
    _base, ext = split_extension(original_name)

    # Reserve the metadata record first so we have a server-generated id
    # to name the physical file after - it starts at size 0 and gets
    # patched once the stream finishes.
    record = create_file_record(original_name, size=0, extension=ext, folder_id=folder_id, storage_name="")
    dest = storage_path_for(record["id"], ext)

    def _discard_record():
        db = load_metadata()
        db["files"].pop(record["id"], None)
        save_metadata(db)
        dest.unlink(missing_ok=True)

    size = 0
    buffer = bytearray()
    out = open(dest, "wb")
    try:
        async for piece in request.stream():
            buffer.extend(piece)
            size += len(piece)
            if size > config.MAX_UPLOAD_SIZE_BYTES:
                raise HTTPException(status_code=413, detail="File exceeds maximum upload size")
            if len(buffer) >= WRITE_BUFFER_BYTES:
                await run_in_threadpool(out.write, bytes(buffer))
                buffer.clear()
        if buffer:
            await run_in_threadpool(out.write, bytes(buffer))
    except HTTPException:
        out.close()
        _discard_record()
        raise
    except Exception:
        out.close()
        _discard_record()
        raise HTTPException(status_code=500, detail="Upload failed while writing to disk")
    else:
        out.close()

    return update_file(record["id"], size=size, storage_name=dest.name)
