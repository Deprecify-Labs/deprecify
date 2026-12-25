# /// script
# dependencies = ["playwright", "pillow"]
# ///
"""Take the pictures of the dashboard: the website's (website/public/shots/) and the README's
(docs/images/). They show the example project (tools/example), in the real dashboard, and are taken
with Google Chrome. Run:

    uv run tools/dashboard_images.py [name ...]
"""

from __future__ import annotations

import io
import os
import secrets
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from urllib.parse import quote

from PIL import Image
from playwright.sync_api import Playwright, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "website/public/example.json"
SHOTS, IMAGES = ROOT / "website/public/shots", ROOT / "docs/images"
PORT = 8798
PHONE = (390, 640)
FIX = "shutdown:openai-python-v1-module-api"

# name: (page, window, what to click first). The website has each for a wide window and a phone.
PICTURES = {
    "overview": ("overview", (1280, 760), None),
    "shutdown": ("problems/shutdown:openai-models-2027-01-14", (1180, 760), "Shutdown"),
    "security": ("problems/security:npm:axios", (1180, 760), "Security"),
    "code": ("problems/code:sql:support_bot/web.py", (1180, 760), "Your code"),
    "outdated": ("problems/outdated:pypi:openai", (1180, 760), "Outdated"),
    "licence": ("problems/licence:AGPL-3.0", (1180, 760), "Licence"),
    "unused": ("problems/unused:npm:moment", (1180, 760), "Unused"),
    "fix": (f"fix/{FIX}", (1280, 760), None),
    "packages": ("packages/chart", (960, 640), None),
    "licences": ("licences", (960, 640), None),
    "map": ("map", (960, 640), None),
    "history": ("history", (960, 640), "1 year"),
}
README = {
    "dashboard-overview": ("overview", (1280, 800), None),
    "dashboard-problem": ("problems/shutdown:openai-models-2027-01-14", (1280, 800), None),
    "dashboard-fix": (f"fix/{FIX}", (1280, 800), None),
    "dashboard-packages": ("packages/chart", (1280, 800), None),
}


def take(play: Playwright, start: str, where: tuple, size: tuple[int, int], out: Path) -> None:
    route, _, click = where
    browser = play.chromium.launch(channel="chrome")  # a new one each time: a long one can close
    page = browser.new_page(viewport={"width": size[0], "height": size[1]}, device_scale_factor=2)
    page.goto(start)
    page.wait_for_selector("main .page, main .split")
    name, _, part = route.partition("/")
    if click:  # on the list itself: on a phone, an open problem covers its buttons
        page.evaluate(f"location.hash = '#/{name}'")
        page.wait_for_timeout(150)
        page.get_by_role("button", name=click, exact=True).first.click()
    page.evaluate("to => { location.hash = to }", f"#/{name}/{quote(part, safe='')}".rstrip("/"))
    page.evaluate("document.activeElement?.blur()")
    page.wait_for_timeout(700)
    picture = Image.open(io.BytesIO(page.screenshot()))
    browser.close()
    out.parent.mkdir(parents=True, exist_ok=True)
    picture.convert("RGB").save(out, "WEBP", quality=82, method=6)
    print(out.relative_to(ROOT).as_posix(), f"{out.stat().st_size // 1000} KB")


def main() -> None:
    only, password = set(sys.argv[1:]), secrets.token_urlsafe(24)
    start = f"http://127.0.0.1:{PORT}/#token={password}"
    server = subprocess.Popen(
        ["uv", "run", "-q", "deprecify", "ui", str(REPORT), "--no-browser", "--port", str(PORT)],
        cwd=ROOT, env=os.environ | {"DEPRECIFY_UI_PASSWORD": password}, stdout=subprocess.DEVNULL,
    )  # fmt: skip
    try:
        for _ in range(100):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/", timeout=1).close()
                break
            except OSError:
                time.sleep(0.2)
        with sync_playwright() as play:
            for name, where in PICTURES.items():
                if not only or name in only:
                    take(play, start, where, where[1], SHOTS / f"{name}.webp")
                    take(play, start, where, PHONE, SHOTS / f"{name}-phone.webp")
            for name, where in README.items():
                if not only or name in only:
                    take(play, start, where, where[1], IMAGES / f"{name}.webp")
    finally:
        server.terminate()


if __name__ == "__main__":
    main()
