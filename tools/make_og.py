"""Render the link-preview images for /courses/ with headless Chrome or Edge.

usage (from the site root, after tools/build_courses.py):
    python -I tools/make_og.py

Reads tools/og-list.json, renders tools/og.html for each entry and writes
courses/assets/og/<slug>.jpg (1200x630).
"""
import functools
import http.server
import json
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from urllib.parse import urlencode

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "courses" / "assets" / "og"
BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "google-chrome", "chromium", "msedge",
]


def find_browser():
    for b in BROWSERS:
        if Path(b).exists() or shutil.which(b):
            return b
    sys.exit("no Chrome/Edge found")


def main():
    items = json.loads((ROOT / "tools" / "og-list.json").read_text(encoding="utf-8"))
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    handler = functools.partial(Quiet, directory=str(ROOT))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    browser = find_browser()
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for it in items:
            q = urlencode({"t": it["t"], "n": it["n"], "m": it.get("m", "")})
            png = Path(tmp) / f"{it['slug']}.png"
            subprocess.run([
                browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                f"--user-data-dir={tmp}\\profile", "--window-size=1200,630", "--virtual-time-budget=8000",
                f"--screenshot={png}", f"http://127.0.0.1:{port}/tools/og.html?{q}",
            ], check=True, capture_output=True, timeout=90)
            img = Image.open(png).convert("RGB").crop((0, 0, 1200, 630))
            img.save(OUT / f"{it['slug']}.jpg", quality=86, optimize=True, progressive=True)
            print(it["slug"], img.size)
    srv.shutdown()


if __name__ == "__main__":
    main()
