"""
DataDocks - config.py
----------------------
Central configuration for the DataDocks personal cloud server.
Author: 0xNors

All paths, limits and constants used across the app live here so the
rest of the codebase never hardcodes a path or a magic number.
"""

import os
import sys
from pathlib import Path

# ----------------------------------------------------------------------
# Identity
# ----------------------------------------------------------------------
SERVER_NAME = "DataDocks"
SERVER_VERSION = "1.0.0"
OWNER_NAME = "0xNors"

# ----------------------------------------------------------------------
# Accounts / authentication
# ----------------------------------------------------------------------
# Passwords: PBKDF2-HMAC-SHA256 via stdlib hashlib (no extra dependency),
# per-user random salt, high iteration count per current OWASP guidance.
PBKDF2_ITERATIONS = 320_000
MIN_USERNAME_LENGTH = 3
MIN_PASSWORD_LENGTH = 8
MIN_PHONE_DIGITS = 7

# Sessions are opaque random tokens held server-side in memory and sent
# by the client as `Authorization: Bearer <token>` - never as a cookie
# and never persisted client-side (no cookie, no localStorage). That is
# what makes every page refresh require a fresh login: the token lives
# only in a JS variable, which is wiped the instant the page reloads.
SESSION_TTL_MINUTES = 60

# One-time passcodes sent at login (2nd factor, in addition to password).
OTP_LENGTH = 6
OTP_TTL_SECONDS = 300              # 5 minutes to enter the code
OTP_MAX_ATTEMPTS = 5               # wrong guesses allowed before restart
OTP_RESEND_COOLDOWN_SECONDS = 30   # minimum gap between "resend code" taps

# ----------------------------------------------------------------------
# Core paths
# ----------------------------------------------------------------------
# When packaged as an .exe (PyInstaller), two different folders matter:
#   - BUNDLE_DIR : read-only bundled resources (templates/, static/)
#   - BASE_DIR   : the folder the .exe lives in -> user data (uploads/, database/)
# Running normally with `python server.py`, both are the project folder.
FROZEN = getattr(sys, "frozen", False)
if FROZEN:
    BUNDLE_DIR = Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
    # User data lives in a stable per-user folder, so the .exe itself stays
    # a single clean file you can put anywhere (Desktop, USB, etc).
    _default_data = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "DataDocks"
    BASE_DIR = Path(os.environ.get("DATADOCKS_DATA_DIR", _default_data))
    BASE_DIR.mkdir(parents=True, exist_ok=True)
else:
    BASE_DIR = Path(__file__).resolve().parent
    BUNDLE_DIR = BASE_DIR

DATABASE_DIR = BASE_DIR / "database"
METADATA_PATH = DATABASE_DIR / "metadata.json"

UPLOAD_DIR = BASE_DIR / "uploads"          # flat storage for finished files

TEMPLATES_DIR = BUNDLE_DIR / "templates"
STATIC_DIR = BUNDLE_DIR / "static"

# Make sure the directories that must exist on disk actually do.
for _dir in (DATABASE_DIR, UPLOAD_DIR):
    _dir.mkdir(parents=True, exist_ok=True)

# ----------------------------------------------------------------------
# Network
# ----------------------------------------------------------------------
HOST = os.environ.get("DATADOCKS_HOST", "127.0.0.1" if FROZEN else "0.0.0.0")   # exe app: this PC only
PORT = int(os.environ.get("DATADOCKS_PORT", "8000"))

# ----------------------------------------------------------------------
# Upload limits
# ----------------------------------------------------------------------
# Uploads are a single direct multipart stream straight to disk - no
# chunking, no reassembly step. That trades away byte-level resume for
# meaningfully faster and lower-overhead uploads, especially with several
# files going up at once (each file is one HTTP request instead of dozens
# of small chunk requests competing for the browser's connection pool).
MAX_UPLOAD_SIZE_BYTES = 10 * 1024 ** 3        # 10 GB per file, hard ceiling
UPLOAD_STREAM_BLOCK_BYTES = 4 * 1024 * 1024   # disk write block size

# ----------------------------------------------------------------------
# Preview limits
# ----------------------------------------------------------------------
TEXT_PREVIEW_MAX_BYTES = 2 * 1024 * 1024      # 2 MB cap for inline text/code preview

# ----------------------------------------------------------------------
# Security - filenames/paths
# ----------------------------------------------------------------------
# Physical files are always stored under a server-generated id, so user
# input never reaches the filesystem path directly (see modules/files.py
# sanitize_filename + build_storage_path). These patterns exist as a
# defense-in-depth guard against anyone trying to smuggle a path through
# metadata fields.
FORBIDDEN_NAME_CHARS = set('/\\:*?"<>|\x00')
MAX_FILENAME_LENGTH = 255

# Server-side paths that must never be exposed through any file API,
# regardless of what a client requests.
PROTECTED_PATHS = {
    "config.py",
    "server.py",
    ".env",
    "database/metadata.json",
}

# ----------------------------------------------------------------------
# Misc
# ----------------------------------------------------------------------
DEFAULT_VIEW = "grid"   # grid | list
