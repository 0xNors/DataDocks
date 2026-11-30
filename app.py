"""
DataDocks - app.py
Desktop launcher: runs the server in the background and shows DataDocks
in its own native window (like any normal Windows app - no browser tab).
This is the entry point used for DataDocks.exe.
"""
import os
import socket
import sys
import threading
import time
import urllib.request

import uvicorn

import config
from server import app as fastapi_app


def _free_port(preferred: int) -> int:
    for port in (preferred, 0):
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", port))
                return s.getsockname()[1]
            except OSError:
                continue
    return preferred


def main() -> None:
    port = _free_port(config.PORT)
    server = uvicorn.Server(uvicorn.Config(
        fastapi_app, host="127.0.0.1", port=port, log_config=None, access_log=False))
    threading.Thread(target=server.run, daemon=True).start()

    url = f"http://127.0.0.1:{port}"
    for _ in range(100):                      # wait up to ~10 s for startup
        try:
            urllib.request.urlopen(url, timeout=1)
            break
        except Exception:
            time.sleep(0.1)

    try:
        import webview
        webview.settings["ALLOW_DOWNLOADS"] = True
        webview.create_window("DataDocks", url, width=1280, height=820,
                              min_size=(900, 600), text_select=True)
        webview.start()
    except Exception:
        # Fallback if the native window is unavailable: open the default browser.
        import webbrowser
        webbrowser.open(url)
        try:
            while True:
                time.sleep(3600)
        except KeyboardInterrupt:
            pass
    server.should_exit = True


if __name__ == "__main__":
    main()
