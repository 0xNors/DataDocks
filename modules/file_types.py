"""
DataDocks - modules/file_types.py
----------------------------------
Extension database used across the app to classify files, pick an icon,
decide MIME type, and decide whether a browser-native preview is possible.

Design note:
Unknown extensions are NOT blocked. get_file_type() always returns a
usable record (falling back to DEFAULT_TYPE) so upload / download /
rename / delete keep working for literally any file extension a user
throws at the server. This file is intentionally a plain dict so adding
support for another extension is a one-line addition.
"""

from __future__ import annotations

CATEGORIES = [
    "document", "office", "image", "video", "audio", "archive",
    "programming", "database", "configuration", "system",
    "virtual_machine", "design", "security", "font", "other",
]

# Fallback used for any extension not present in FILE_TYPES below.
DEFAULT_TYPE = {
    "category": "other",
    "mime": "application/octet-stream",
    "preview": False,
    "icon": "generic",
}

FILE_TYPES: dict[str, dict] = {
    # ---------------- DOCUMENTS ----------------
    "pdf":  {"category": "document", "mime": "application/pdf", "preview": True, "icon": "pdf"},
    "doc":  {"category": "document", "mime": "application/msword", "preview": False, "icon": "doc"},
    "docx": {"category": "document", "mime": "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "preview": False, "icon": "doc"},
    "txt":  {"category": "document", "mime": "text/plain", "preview": True, "icon": "text"},
    "rtf":  {"category": "document", "mime": "application/rtf", "preview": False, "icon": "doc"},
    "odt":  {"category": "document", "mime": "application/vnd.oasis.opendocument.text", "preview": False, "icon": "doc"},
    "md":   {"category": "document", "mime": "text/markdown", "preview": True, "icon": "text"},
    "tex":  {"category": "document", "mime": "application/x-tex", "preview": True, "icon": "text"},
    "epub": {"category": "document", "mime": "application/epub+zip", "preview": False, "icon": "book"},
    "mobi": {"category": "document", "mime": "application/x-mobipocket-ebook", "preview": False, "icon": "book"},

    # ---------------- OFFICE ----------------
    "xls":  {"category": "office", "mime": "application/vnd.ms-excel", "preview": False, "icon": "sheet"},
    "xlsx": {"category": "office", "mime": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "preview": False, "icon": "sheet"},
    "csv":  {"category": "office", "mime": "text/csv", "preview": True, "icon": "sheet"},
    "ods":  {"category": "office", "mime": "application/vnd.oasis.opendocument.spreadsheet", "preview": False, "icon": "sheet"},
    "ppt":  {"category": "office", "mime": "application/vnd.ms-powerpoint", "preview": False, "icon": "slide"},
    "pptx": {"category": "office", "mime": "application/vnd.openxmlformats-officedocument.presentationml.presentation", "preview": False, "icon": "slide"},
    "odp":  {"category": "office", "mime": "application/vnd.oasis.opendocument.presentation", "preview": False, "icon": "slide"},

    # ---------------- IMAGES ----------------
    "jpg":  {"category": "image", "mime": "image/jpeg", "preview": True, "icon": "image"},
    "jpeg": {"category": "image", "mime": "image/jpeg", "preview": True, "icon": "image"},
    "png":  {"category": "image", "mime": "image/png", "preview": True, "icon": "image"},
    "gif":  {"category": "image", "mime": "image/gif", "preview": True, "icon": "image"},
    "webp": {"category": "image", "mime": "image/webp", "preview": True, "icon": "image"},
    "svg":  {"category": "image", "mime": "image/svg+xml", "preview": True, "icon": "image"},
    "bmp":  {"category": "image", "mime": "image/bmp", "preview": True, "icon": "image"},
    "ico":  {"category": "image", "mime": "image/x-icon", "preview": True, "icon": "image"},
    "tiff": {"category": "image", "mime": "image/tiff", "preview": False, "icon": "image"},
    "avif": {"category": "image", "mime": "image/avif", "preview": True, "icon": "image"},
    "heic": {"category": "image", "mime": "image/heic", "preview": False, "icon": "image"},
    "raw":  {"category": "image", "mime": "image/x-raw", "preview": False, "icon": "image"},
    "psd":  {"category": "image", "mime": "image/vnd.adobe.photoshop", "preview": False, "icon": "image"},
    "ai":   {"category": "image", "mime": "application/postscript", "preview": False, "icon": "image"},
    "eps":  {"category": "image", "mime": "application/postscript", "preview": False, "icon": "image"},

    # ---------------- VIDEOS ----------------
    "mp4":  {"category": "video", "mime": "video/mp4", "preview": True, "icon": "video"},
    "mkv":  {"category": "video", "mime": "video/x-matroska", "preview": False, "icon": "video"},
    "avi":  {"category": "video", "mime": "video/x-msvideo", "preview": False, "icon": "video"},
    "mov":  {"category": "video", "mime": "video/quicktime", "preview": True, "icon": "video"},
    "webm": {"category": "video", "mime": "video/webm", "preview": True, "icon": "video"},
    "flv":  {"category": "video", "mime": "video/x-flv", "preview": False, "icon": "video"},
    "wmv":  {"category": "video", "mime": "video/x-ms-wmv", "preview": False, "icon": "video"},
    "m4v":  {"category": "video", "mime": "video/x-m4v", "preview": True, "icon": "video"},
    "mpeg": {"category": "video", "mime": "video/mpeg", "preview": False, "icon": "video"},
    "3gp":  {"category": "video", "mime": "video/3gpp", "preview": False, "icon": "video"},

    # ---------------- AUDIO ----------------
    "mp3":  {"category": "audio", "mime": "audio/mpeg", "preview": True, "icon": "audio"},
    "wav":  {"category": "audio", "mime": "audio/wav", "preview": True, "icon": "audio"},
    "flac": {"category": "audio", "mime": "audio/flac", "preview": True, "icon": "audio"},
    "aac":  {"category": "audio", "mime": "audio/aac", "preview": True, "icon": "audio"},
    "ogg":  {"category": "audio", "mime": "audio/ogg", "preview": True, "icon": "audio"},
    "m4a":  {"category": "audio", "mime": "audio/mp4", "preview": True, "icon": "audio"},
    "wma":  {"category": "audio", "mime": "audio/x-ms-wma", "preview": False, "icon": "audio"},
    "opus": {"category": "audio", "mime": "audio/opus", "preview": True, "icon": "audio"},

    # ---------------- ARCHIVES ----------------
    "zip":  {"category": "archive", "mime": "application/zip", "preview": False, "icon": "archive"},
    "rar":  {"category": "archive", "mime": "application/vnd.rar", "preview": False, "icon": "archive"},
    "7z":   {"category": "archive", "mime": "application/x-7z-compressed", "preview": False, "icon": "archive"},
    "tar":  {"category": "archive", "mime": "application/x-tar", "preview": False, "icon": "archive"},
    "gz":   {"category": "archive", "mime": "application/gzip", "preview": False, "icon": "archive"},
    "bz2":  {"category": "archive", "mime": "application/x-bzip2", "preview": False, "icon": "archive"},
    "xz":   {"category": "archive", "mime": "application/x-xz", "preview": False, "icon": "archive"},
    "iso":  {"category": "archive", "mime": "application/x-iso9660-image", "preview": False, "icon": "archive"},

    # ---------------- PROGRAMMING ----------------
    "py":   {"category": "programming", "mime": "text/x-python", "preview": True, "icon": "code"},
    "js":   {"category": "programming", "mime": "text/javascript", "preview": True, "icon": "code"},
    "ts":   {"category": "programming", "mime": "text/typescript", "preview": True, "icon": "code"},
    "html": {"category": "programming", "mime": "text/html", "preview": True, "icon": "code"},
    "css":  {"category": "programming", "mime": "text/css", "preview": True, "icon": "code"},
    "java": {"category": "programming", "mime": "text/x-java-source", "preview": True, "icon": "code"},
    "cpp":  {"category": "programming", "mime": "text/x-c++src", "preview": True, "icon": "code"},
    "c":    {"category": "programming", "mime": "text/x-csrc", "preview": True, "icon": "code"},
    "php":  {"category": "programming", "mime": "application/x-httpd-php", "preview": True, "icon": "code"},
    "go":   {"category": "programming", "mime": "text/x-go", "preview": True, "icon": "code"},
    "rust": {"category": "programming", "mime": "text/rust", "preview": True, "icon": "code"},
    "rb":   {"category": "programming", "mime": "text/x-ruby", "preview": True, "icon": "code"},
    "swift":{"category": "programming", "mime": "text/x-swift", "preview": True, "icon": "code"},
    "kt":   {"category": "programming", "mime": "text/x-kotlin", "preview": True, "icon": "code"},
    "dart": {"category": "programming", "mime": "text/x-dart", "preview": True, "icon": "code"},
    "lua":  {"category": "programming", "mime": "text/x-lua", "preview": True, "icon": "code"},
    "sql":  {"category": "programming", "mime": "application/sql", "preview": True, "icon": "code"},

    # ---------------- DATABASE ----------------
    "db":       {"category": "database", "mime": "application/octet-stream", "preview": False, "icon": "database"},
    "sqlite":   {"category": "database", "mime": "application/vnd.sqlite3", "preview": False, "icon": "database"},
    "sqlite3":  {"category": "database", "mime": "application/vnd.sqlite3", "preview": False, "icon": "database"},
    "json":     {"category": "database", "mime": "application/json", "preview": True, "icon": "code"},
    "xml":      {"category": "database", "mime": "application/xml", "preview": True, "icon": "code"},
    "yaml":     {"category": "database", "mime": "application/x-yaml", "preview": True, "icon": "code"},
    "yml":      {"category": "database", "mime": "application/x-yaml", "preview": True, "icon": "code"},
    "mongodb":  {"category": "database", "mime": "application/octet-stream", "preview": False, "icon": "database"},
    "bson":     {"category": "database", "mime": "application/octet-stream", "preview": False, "icon": "database"},

    # ---------------- CONFIGURATION ----------------
    "env":        {"category": "configuration", "mime": "text/plain", "preview": True, "icon": "config"},
    "ini":        {"category": "configuration", "mime": "text/plain", "preview": True, "icon": "config"},
    "cfg":        {"category": "configuration", "mime": "text/plain", "preview": True, "icon": "config"},
    "conf":       {"category": "configuration", "mime": "text/plain", "preview": True, "icon": "config"},
    "toml":       {"category": "configuration", "mime": "text/plain", "preview": True, "icon": "config"},
    "properties": {"category": "configuration", "mime": "text/plain", "preview": True, "icon": "config"},

    # ---------------- SYSTEM FILES ----------------
    "exe": {"category": "system", "mime": "application/x-msdownload", "preview": False, "icon": "system"},
    "msi": {"category": "system", "mime": "application/x-msi", "preview": False, "icon": "system"},
    "dll": {"category": "system", "mime": "application/x-msdownload", "preview": False, "icon": "system"},
    "bat": {"category": "system", "mime": "text/plain", "preview": True, "icon": "system"},
    "cmd": {"category": "system", "mime": "text/plain", "preview": True, "icon": "system"},
    "ps1": {"category": "system", "mime": "text/plain", "preview": True, "icon": "system"},
    "sh":  {"category": "system", "mime": "text/x-sh", "preview": True, "icon": "system"},
    "deb": {"category": "system", "mime": "application/vnd.debian.binary-package", "preview": False, "icon": "system"},
    "rpm": {"category": "system", "mime": "application/x-rpm", "preview": False, "icon": "system"},
    "dmg": {"category": "system", "mime": "application/x-apple-diskimage", "preview": False, "icon": "system"},

    # ---------------- VIRTUAL MACHINES ----------------
    "vmdk": {"category": "virtual_machine", "mime": "application/octet-stream", "preview": False, "icon": "vm"},
    "vdi":  {"category": "virtual_machine", "mime": "application/octet-stream", "preview": False, "icon": "vm"},
    "vhd":  {"category": "virtual_machine", "mime": "application/octet-stream", "preview": False, "icon": "vm"},
    "vhdx": {"category": "virtual_machine", "mime": "application/octet-stream", "preview": False, "icon": "vm"},
    "qcow": {"category": "virtual_machine", "mime": "application/octet-stream", "preview": False, "icon": "vm"},
    "ova":  {"category": "virtual_machine", "mime": "application/octet-stream", "preview": False, "icon": "vm"},
    "ovf":  {"category": "virtual_machine", "mime": "application/octet-stream", "preview": False, "icon": "vm"},

    # ---------------- DESIGN ----------------
    "dwg":    {"category": "design", "mime": "application/acad", "preview": False, "icon": "design"},
    "dxf":    {"category": "design", "mime": "application/dxf", "preview": False, "icon": "design"},
    "blend":  {"category": "design", "mime": "application/octet-stream", "preview": False, "icon": "design"},
    "obj":    {"category": "design", "mime": "text/plain", "preview": False, "icon": "design"},
    "fbx":    {"category": "design", "mime": "application/octet-stream", "preview": False, "icon": "design"},
    "fig":    {"category": "design", "mime": "application/octet-stream", "preview": False, "icon": "design"},
    "sketch": {"category": "design", "mime": "application/octet-stream", "preview": False, "icon": "design"},
    "xd":     {"category": "design", "mime": "application/octet-stream", "preview": False, "icon": "design"},

    # ---------------- SECURITY FILES ----------------
    "pem":    {"category": "security", "mime": "application/x-pem-file", "preview": True, "icon": "security"},
    "crt":    {"category": "security", "mime": "application/x-x509-ca-cert", "preview": False, "icon": "security"},
    "cer":    {"category": "security", "mime": "application/pkix-cert", "preview": False, "icon": "security"},
    "key":    {"category": "security", "mime": "application/pkcs8", "preview": False, "icon": "security"},
    "p12":    {"category": "security", "mime": "application/x-pkcs12", "preview": False, "icon": "security"},
    "pfx":    {"category": "security", "mime": "application/x-pkcs12", "preview": False, "icon": "security"},
    "pcap":   {"category": "security", "mime": "application/vnd.tcpdump.pcap", "preview": False, "icon": "security"},
    "pcapng": {"category": "security", "mime": "application/vnd.tcpdump.pcap", "preview": False, "icon": "security"},

    # ---------------- FONTS ----------------
    "ttf":   {"category": "font", "mime": "font/ttf", "preview": False, "icon": "font"},
    "otf":   {"category": "font", "mime": "font/otf", "preview": False, "icon": "font"},
    "woff":  {"category": "font", "mime": "font/woff", "preview": False, "icon": "font"},
    "woff2": {"category": "font", "mime": "font/woff2", "preview": False, "icon": "font"},
}


def get_file_type(extension: str) -> dict:
    """
    Look up an extension (without the leading dot, any case) and return
    its {category, mime, preview, icon} record. Unknown extensions
    (including no extension at all) fall back to DEFAULT_TYPE - they are
    never rejected, only generically labelled.
    """
    if not extension:
        return dict(DEFAULT_TYPE)
    return dict(FILE_TYPES.get(extension.lower().lstrip("."), DEFAULT_TYPE))


def is_text_previewable(extension: str) -> bool:
    """True for extensions that should be rendered as syntax-highlighted text."""
    info = get_file_type(extension)
    return info["preview"] and info["mime"].startswith(("text/", "application/json",
                                                          "application/xml", "application/x-yaml",
                                                          "application/sql", "application/x-tex"))


def all_categories() -> list[str]:
    return list(CATEGORIES)
