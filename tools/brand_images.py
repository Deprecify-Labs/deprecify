"""Remake the README's hero and diagram (docs/images/), the picture that a shared link shows
(website/public/og.jpg) and the social banners (docs/brand/social/).

Drawn as HTML with Deprecify's one theme, and photographed by headless Google Chrome. The
dashboard in them is the picture that tools/dashboard_images.py takes, so run that first. Run:

    uv run python tools/brand_images.py [name ...]
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THEME = (ROOT / "src/deprecify/theme/theme.css").as_uri()
LOGO = (ROOT / "docs/brand/deprecify-logo-white.svg").as_uri()
SHOT = (ROOT / "website/public/shots/overview.webp").as_uri()
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

STYLE = """
* { margin: 0; box-sizing: border-box; }
html, body { width: var(--w); height: var(--h); overflow: hidden; }
body { position: relative; font-family: var(--text); color: var(--card); }
body.sky { background: linear-gradient(#0b1233, #14266a 34%, #2b56c4 58%, #7f9fe6 76%,
  #ffd0a6 92%, #ff9d63); }
body.plain { background: var(--page); color: var(--ink); }
.sun { position: absolute; border-radius: 50%; background: var(--sun);
  box-shadow: 0 0 90px 24px #ffb76552; }
.land { position: absolute; inset: auto 0 0; background: #0b1233; }
.words, .shot { position: absolute; }
.shot { border-radius: 12px; box-shadow: 0 0 0 1px #101a3a26, 0 30px 70px -20px #0b1233b3; }
h1 { font: 620 1em/1.02 var(--display); letter-spacing: -.032em; }
p { color: #c9d5fb; line-height: 1.45; }
code { font-family: var(--mono); font-size: .86em; color: var(--card); white-space: nowrap; }
.words img { display: block; }
.column { position: absolute; top: 40px; display: grid; gap: 10px; align-content: start; }
.column h2 { font: 620 17px/1 var(--display); letter-spacing: -.01em; margin-bottom: 4px; }
.box { padding: 11px 14px 12px; border: 1.5px solid var(--line); border-radius: 10px;
  background: var(--card); }
.box b { display: block; font: 620 15px/1.25 var(--display); }
.box span { display: block; margin-top: 2px; font-size: 13px; line-height: 1.4;
  color: var(--muted); }
.home { padding: 22px 20px; margin: -22px -20px; border-radius: 14px; background: var(--menu);
  color: var(--card); }
.home .box { border-color: transparent; color: var(--ink); }
.home .box { display: grid; grid-template-columns: 26px 1fr; gap: 0 10px; }
.home .box i { grid-row: span 2; font: 640 20px/1.1 var(--display); color: var(--brand); }
.arrow { position: absolute; top: 232px; width: 38px; height: 2px; background: var(--brand); }
.arrow::after { content: ""; position: absolute; right: 0; top: -4px; width: 8px; height: 8px;
  border: solid var(--brand); border-width: 2px 2px 0 0; rotate: 45deg; }
"""

HEAD = "Know what will break your app, and fix it first."


def words(place: str, head: int, sub: int, text: str, logo: int = 0) -> str:
    mark = f'<img src="{LOGO}" height="{logo}" style="margin-bottom:{logo * 0.7:.0f}px">'
    return (
        f'<div class="words" style="{place}">{mark if logo else ""}'
        f'<h1 style="font-size:{head}px">{HEAD}</h1>'
        f'<p style="margin-top:{head * 0.36:.0f}px;font-size:{sub}px">{text}</p></div>'
    )


def sun(x: int, horizon: int, size: int) -> str:
    """A sun that is half down: `x` is its middle."""
    left, top = x - size // 2, horizon - round(size * 0.62)
    return f'<div class="sun" style="left:{left}px;top:{top}px;width:{size}px;height:{size}px">'


def dashboard(x: int, y: int, width: int) -> str:
    return f'<img class="shot" src="{SHOT}" style="left:{x}px;top:{y}px;width:{width}px">'


def banner(height: int, horizon: int, x: int, size: int, text: str) -> str:
    land = f'<div class="land" style="height:{height - horizon}px"></div>'
    dusk = "#0b1233, #14266a 45%, #2b56c4 78%, #7f9fe6 90%, #ffd0a6 97%, #ff9d63"
    land += f"<style>body.sky {{ background: linear-gradient({dusk}) 0 0 / 100% {horizon}px }}"
    land += "p { color: var(--card); }</style>"
    return sun(x, horizon, size) + "</div>" + land + text


def box(title: str, text: str, number: int = 0) -> str:
    return (
        f'<div class="box">{f"<i>{number}</i>" if number else ""}<b>{title}</b>'
        f"<span>{text}</span></div>"
    )


FREE = "Free and open source. Your code stays on your computer."
INSTALL = "Free and open source &nbsp; <code>pipx install deprecify</code>"

HERO = (
    words("left:44px;top:42px;width:520px", 46, 17, FREE)
    + sun(640, 246, 230) + "</div>" + dashboard(44, 246, 812)
)  # fmt: skip
SHARED = (
    words("left:64px;top:56px;width:760px", 66, 25, FREE)
    + sun(890, 342, 330) + "</div>" + dashboard(64, 342, 1072)
)  # fmt: skip
DIAGRAM = (
    '<div class="column" style="left:28px;width:230px"><h2>What it reads</h2>'
    + box("Your code", "Python, JavaScript, TypeScript and Java, and your settings files")
    + box("Your packages", "16 kinds of package and lock files")
    + box("Public data", "153 dated API shutdowns and changes, a daily security list, and the "
          "package registries")
    + '</div><div class="arrow" style="left:266px"></div>'
    '<div class="column home" style="left:332px;width:292px"><h2>On your computer</h2>'
    + box("Read", "Your code is never run or sent", 1)
    + box("Check", "Six kinds of problem", 2)
    + box("Fix", "On a copy, every line shown", 3)
    + box("Test", "Your tests, in Docker, offline", 4)
    + box("Save", "Only to a new branch", 5)
    + '</div><div class="arrow" style="left:612px"></div>'
    '<div class="column" style="left:664px;width:208px"><h2>Where you see it</h2>'
    + box("Dashboard", "<span>In your browser, answering only to you</span>")
    + box("Terminal", "Text, JSON, HTML, Markdown or SARIF")
    + box("GitHub Action", "What is new in a pull request")
    + box("AI assistants", "They ask before they write")
    + "</div>"
)  # fmt: skip

IMAGES = {
    # name: (folder, width, height, pixel ratio, class, body)
    "readme-hero.jpg": ("docs/images", 900, 470, 2, "sky", HERO),
    "how-it-works.png": ("docs/images", 900, 468, 2, "plain", DIAGRAM),
    "og.jpg": ("website/public", 1200, 630, 1, "sky", SHARED),
    # X header. The profile picture covers the lower left.
    "x-header-1500x500.png": ("docs/brand/social", 1500, 500, 1, "sky", banner(
        500, 420, 1180, 340, words("left:96px;top:84px;width:800px", 66, 26, INSTALL))),
    # LinkedIn company page cover. The logo covers the lower left.
    "linkedin-page-cover-1128x191.png": ("docs/brand/social", 1128, 191, 1, "sky", banner(
        191, 160, 960, 150, words("left:300px;top:36px;width:560px", 34, 16, INSTALL))),
    # A personal LinkedIn profile. The photo covers the lower left.
    "linkedin-profile-banner-1584x396.png": ("docs/brand/social", 1584, 396, 1, "sky", banner(
        396, 330, 1330, 280, words("left:480px;top:56px;width:640px", 50, 20, INSTALL, 38))),
    # YouTube. Every device shows the middle 1546 x 423 (x 507 to 2053, y 508 to 931).
    "youtube-banner-2560x1440.jpg": ("docs/brand/social", 2560, 1440, 1, "sky", banner(
        1440, 925, 1840, 340, words("left:560px;top:530px;width:960px", 66, 28, INSTALL, 48))),
}  # fmt: skip


def main() -> None:
    only = set(sys.argv[1:])
    with tempfile.TemporaryDirectory() as tmp:
        for name, (folder, width, height, ratio, kind, body) in IMAGES.items():
            if only and name not in only:
                continue
            page = Path(tmp) / f"{name}.html"
            css = f":root {{ --w: {width}px; --h: {height}px; }}{STYLE}"
            page.write_text(
                f'<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="{THEME}">'
                f'<style>{css}</style><body class="{kind}">{body}',
                encoding="utf-8",
            )
            out = ROOT / folder / name
            out.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(
                [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                 f"--force-device-scale-factor={ratio}", "--allow-file-access-from-files",
                 "--virtual-time-budget=3000", f"--window-size={width},{height}",
                 f"--screenshot={out}", page.as_uri()],
                check=True, capture_output=True,
            )  # fmt: skip
            print(out.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    main()
