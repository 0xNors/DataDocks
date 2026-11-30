"""
DataDocks - server.py
-----------------------
Main entrypoint for the DataDocks personal cloud server.
Author: 0xNors

Run with:
    python server.py

Then open:
    http://localhost:8000

The app is a plain FastAPI instance that mounts one router per feature
module (upload, files, download, preview, delete, folders, search) and
serves the single-page dashboard from templates/index.html.
"""

from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import JSONResponse
from fastapi.exceptions import HTTPException as StarletteHTTPException

import config
from modules import upload, files, download, preview, delete, folders, search

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("datadocks")


@asynccontextmanager
async def lifespan(app: FastAPI):
    files.load_metadata()  # creates database/metadata.json if missing
    logger.info(f"{config.SERVER_NAME} starting for {config.OWNER_NAME}")
    logger.info(f"Storage: {config.UPLOAD_DIR}")
    logger.info(f"Listening on http://{config.HOST}:{config.PORT} (open http://localhost:{config.PORT})")
    yield
    logger.info(f"{config.SERVER_NAME} shutting down")


app = FastAPI(title=config.SERVER_NAME, version=config.SERVER_VERSION, lifespan=lifespan)

# ----------------------------------------------------------------------
# Static assets + templates
# ----------------------------------------------------------------------
app.mount("/static", StaticFiles(directory=str(config.STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(config.TEMPLATES_DIR))

# ----------------------------------------------------------------------
# Feature routers
# Note: uploads/ itself is never mounted as a static directory - every
# file access goes through the API and is resolved via metadata.json,
# which is what keeps arbitrary filesystem access off the table.
# ----------------------------------------------------------------------
app.include_router(files.router)
app.include_router(upload.router)
app.include_router(download.router)
app.include_router(preview.router)
app.include_router(delete.router)
app.include_router(folders.router)
app.include_router(search.router)


@app.exception_handler(StarletteHTTPException)
async def http_error_handler(request: Request, exc: StarletteHTTPException):
    # Keep API errors as clean JSON instead of FastAPI's default HTML page.
    if request.url.path.startswith("/api"):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
    raise exc


@app.get("/")
def dashboard(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
        {"server_name": config.SERVER_NAME, "owner": config.OWNER_NAME},
    )


def _open_browser_later():
    import threading, time, webbrowser

    def _open():
        time.sleep(1.5)
        webbrowser.open(f"http://localhost:{config.PORT}")

    threading.Thread(target=_open, daemon=True).start()


if __name__ == "__main__":
    # Passing the app object (not "server:app") is required for the .exe build.
    if config.FROZEN or os.environ.get("DATADOCKS_OPEN_BROWSER") == "1":
        _open_browser_later()
    uvicorn.run(app, host=config.HOST, port=config.PORT, reload=False, log_config=None)
