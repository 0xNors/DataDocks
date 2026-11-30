"""
DataDocks - modules/search.py
--------------------------------
Instant search across filename, extension, category and folder.
Deliberately simple substring matching over metadata.json - fast enough
for a personal/home-server file count, no external index needed.
"""

from __future__ import annotations

from fastapi import APIRouter

from modules.files import list_files
from modules.folders import list_folders

router = APIRouter(prefix="/api", tags=["search"])


@router.get("/search")
def api_search(q: str = "", category: str | None = None, folder_id: str | None = None):
    q = q.strip()
    file_results = list_files(folder_id=folder_id if folder_id else "__any__",
                               category=category, view="all", query=q or None)

    folder_results = []
    if q:
        needle = q.lower()
        folder_results = [f for f in list_folders("__any__") if needle in f["name"].lower()]

    return {"files": file_results, "folders": folder_results, "query": q}
