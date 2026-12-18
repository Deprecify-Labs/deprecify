"""Remake the README's hero and diagram (docs/images/) and the social banners (docs/brand/social/).

Drawn as HTML in the brand's fonts, with the website's 3D tower, and photographed by headless
Chrome. Needs Google Chrome and the website's packages (`npm ci` in website/). Run:

    python tools/brand_images.py [path to Chrome]
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "website/node_modules/@fontsource-variable"
TOWER = (ROOT / "website/public/tower.webp").as_uri()
LOGO = (ROOT / "docs/brand/deprecify-logo.svg").as_uri()
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def font(family: str, name: str, weights: str) -> str:
    src = (FONTS / name / "files" / f"{name}-latin-wght-normal.woff2").as_uri()
    return f"@font-face {{ font-family: {family}; src: url({src}); font-weight: {weights}; }}"


STYLE = "\n".join(
    [
        font("FD", "funnel-display", "300 800"),
        font("FS", "funnel-sans", "300 800"),
        font("JB", "jetbrains-mono", "100 800"),
        """
* { margin: 0; box-sizing: border-box; }
html, body { width: var(--w); height: var(--h); overflow: hidden; }
body { position: relative; font-family: FS; color: #101a3a;
  background: linear-gradient(115deg, #e6efff 0%, #f3f1ff 45%, #ffe1c9 100%); }
.sun { position: absolute; border-radius: 50%; background: radial-gradient(circle at 50% 42%,
  #ffe08a 0%, #ffbe7a 34%, rgba(255,138,92,.85) 56%, rgba(255,106,69,0) 71%); }
.tower, .text, .term { position: absolute; }
h1 { font-size: 1em; font-family: FD; font-weight: 650;
  letter-spacing: -0.02em; line-height: 1.02; }
h1 em { font-style: normal; background: linear-gradient(90deg, #ff4b45, #ff8a3d);
  -webkit-background-clip: text; background-clip: text; color: transparent; }
p { color: #3a4568; }
code { font-family: JB; font-weight: 500; color: #2b59ff; white-space: nowrap; }
.term { background: #101a3a; border-radius: 14px; color: #dfe6ff; overflow: hidden;
  box-shadow: 0 24px 60px rgba(16, 26, 58, .28), 0 2px 6px rgba(16, 26, 58, .2); }
.term .bar { display: flex; gap: 7px; align-items: center; padding: 11px 14px;
  background: #18244d; font: 500 11px JB; color: #8d9bd0; }
.term .bar i { width: 10px; height: 10px; border-radius: 50%; background: #3a4a85; }
.term .bar span { margin-left: 10px; }
.term pre { font: 500 12.2px/1.62 JB; padding: 14px 18px 16px; white-space: pre; }
.dim { color: #8d9bd0; } .red { color: #ff6b65; } .amb { color: #ffb02e; }
.t { color: #fff; font-weight: 700; } .b { font-weight: 700; } .blue { color: #8fb0ff; }
.col { position: absolute; top: 64px; display: flex; flex-direction: column; gap: 12px; }
.col h2 { font: 650 13px FD; letter-spacing: .08em; text-transform: uppercase; color: #5b678f; }
.card { background: rgba(255,255,255,.86); border: 1px solid #dfe5f5; border-radius: 12px;
  padding: 11px 14px; box-shadow: 0 6px 18px rgba(16, 26, 58, .06); }
.card b { display: block; font: 650 15px FD; margin-bottom: 3px; }
.card span { font-size: 12.5px; line-height: 1.4; color: #3a4568; display: block; }
.step { display: flex; gap: 12px; align-items: flex-start; }
.step .n { flex: none; width: 26px; height: 26px; border-radius: 8px; background: #2b59ff;
  color: #fff; font: 700 14px FD; display: grid; place-items: center; margin-top: 1px; }
.core { background: rgba(255,255,255,.6); border: 1.5px solid #b9c8ff; border-radius: 18px;
  padding: 16px; gap: 10px; }
.arrow { position: absolute; font: 400 30px FS; color: #2b59ff; }
""",
    ]
)

HEAD = "<h1>Catch API changes <em>before they break</em> your app.</h1>"
SUB = "<p>Free and open source &middot; <code>pipx install deprecify</code></p>"


def banner(sun: str, tower: str, text: str, size: tuple[int, int, int], logo: int = 0) -> str:
    """Sun and tower positions as CSS, then the text box's position, and font sizes."""
    head, sub, gap = size
    mark = f'<img src="{LOGO}" style="height:{logo}px;margin-bottom:{logo * 0.6:.0f}px">'
    return (
        f'<div class="sun" style="{sun}"></div>'
        f'<img class="tower" src="{TOWER}" style="{tower}">'
        f'<div class="text" style="{text}">{mark if logo else ""}'
        f'<div style="font-size:{head}px">{HEAD}</div>'
        f'<div style="margin-top:{gap}px;font-size:{sub}px">{SUB}</div></div>'
    )


# The README's hero: a real `deprecify check` run (shortened) beside the tower at sunset.
TERMINAL = """<span class="blue">$</span> deprecify check .
<span class="dim">Checked 2 files (2 Python) against 153 deprecations</span>

<span class="red b">OVERDUE (2)</span>
  <span class="red">✖</span> <span class="t">openai.ChatCompletion was removed in openai 1.0</span>
      <span class="dim">app/reply.py:5</span>    openai.ChatCompletion.create
  <span class="red">✖</span> <span class="t">Claude Sonnet 4.5 retires on the Claude API</span>
      <span class="dim">app/summary.py:8</span>  claude-sonnet-4-5

<span class="amb b">WITHIN 30 DAYS (1)</span>
  <span class="amb">▲</span> <span class="t">GPT-4o shuts down on the OpenAI API, 14 Jan 2027</span>
      <span class="dim">app/reply.py:6</span>    gpt-4o

<span class="dim">3 deprecations affect this code: 2 overdue, 1 within 30 days.</span>"""

HERO = (
    '<div class="sun" style="width:560px;height:560px;left:470px;top:-70px"></div>'
    f'<img class="tower" src="{TOWER}" style="height:430px;left:500px;top:10px">'
    '<div class="term" style="left:40px;top:62px;width:520px">'
    '<div class="bar"><i></i><i></i><i></i><span>~/support-bot</span></div>'
    f"<pre>{TERMINAL}</pre></div>"
)


def card(title: str, text: str) -> str:
    return f'<div class="card"><b>{title}</b><span>{text}</span></div>'


def step(number: int, title: str, text: str) -> str:
    return f'<div class="step"><div class="n">{number}</div>{card(title, text)}</div>'


DIAGRAM = (
    '<div class="sun" style="width:420px;height:420px;left:520px;top:300px;opacity:.35"></div>'
    '<div class="col" style="left:28px;width:230px"><h2>What it reads</h2>'
    + card(
        "Your code",
        "Python, JavaScript, TypeScript and Java; 16 manifest and lockfile "
        "formats; .env, YAML and other settings files",
    )
    + card(
        "Deprecation data",
        "153 entries from 19 providers, each citing the provider's own "
        "notice. A daily watcher proposes updates",
    )
    + card("API specs", "Optional: two versions of an OpenAPI spec, for <code>diff</code>")
    + '</div><div class="arrow" style="left:266px;top:228px">→</div>'
    '<div class="col core" style="left:300px;width:310px;top:52px">'
    "<h2>On your machine</h2>"
    + step(1, "Scan", "Reads syntax trees. Never runs or uploads your code")
    + step(2, "Check", "Matches SDK calls, endpoints and model IDs, and dates each one")
    + step(3, "Migrate", "8 tested recipes. A diff first; <code>--apply</code> writes all or none")
    + step(4, "Verify", "Your tests before and after, in Docker with no network")
    + '</div><div class="arrow" style="left:620px;top:228px">→</div>'
    '<div class="col" style="left:654px;width:220px"><h2>Where you see it</h2>'
    + card("Terminal and reports", "Text, JSON, Markdown, SARIF, HTML")
    + card("Dashboard", "<code>deprecify ui</code>, on 127.0.0.1 only")
    + card("GitHub Action", "Code scanning, a PR comment, fix PRs it never merges")
    + card("MCP server", "AI assistants ask before they write")
    + "</div>"
)

IMAGES = {
    # name: (folder, width, height, pixel ratio, body). Large ones are JPEG, to stay under 1 MB.
    "readme-hero.jpg": ("docs/images", 900, 470, 2, HERO),
    "how-it-works.png": ("docs/images", 900, 500, 2, DIAGRAM),
    # X header. The profile picture covers the lower left.
    "x-header-1500x500.png": ("docs/brand/social", 1500, 500, 1, banner(
        "width:520px;height:520px;left:980px;top:20px",
        "height:470px;left:930px;top:22px",
        "left:96px;top:92px;width:800px", (66, 26, 26))),
    # LinkedIn company page cover. The logo covers the lower left.
    "linkedin-page-cover-1128x191.png": ("docs/brand/social", 1128, 191, 1, banner(
        "width:300px;height:300px;left:840px;top:-30px",
        "height:250px;left:850px;top:-6px",
        "left:300px;top:44px;width:540px", (34, 16, 12))),
    # A personal LinkedIn profile. The photo covers the lower left.
    "linkedin-profile-banner-1584x396.png": ("docs/brand/social", 1584, 396, 1, banner(
        "width:440px;height:440px;left:1100px;top:-10px",
        "height:380px;left:1080px;top:16px",
        "left:480px;top:70px;width:600px", (48, 20, 18), logo=40)),
    # YouTube. Every device shows the middle 1546 x 423 (x 507 to 2053, y 508 to 931).
    "youtube-banner-2560x1440.jpg": ("docs/brand/social", 2560, 1440, 1, banner(
        "width:900px;height:900px;left:1380px;top:270px",
        "height:420px;left:1620px;top:510px",
        "left:560px;top:548px;width:960px", (68, 30, 24), logo=50)),
}  # fmt: skip


def main() -> None:
    chrome = sys.argv[1] if len(sys.argv) > 1 else CHROME
    only = sys.argv[2:]
    with tempfile.TemporaryDirectory() as tmp:
        for name, (folder, width, height, ratio, body) in IMAGES.items():
            if only and name not in only:
                continue
            page = Path(tmp) / f"{name}.html"
            css = f":root {{ --w: {width}px; --h: {height}px; }}{STYLE}"
            page.write_text(
                f"<!doctype html><meta charset=utf-8><style>{css}</style>{body}", encoding="utf-8"
            )
            out = ROOT / folder / name
            out.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(
                [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                 f"--force-device-scale-factor={ratio}", "--allow-file-access-from-files",
                 "--virtual-time-budget=3000", f"--window-size={width},{height}",
                 f"--screenshot={out}", page.as_uri()],
                check=True, capture_output=True,
            )  # fmt: skip
            print(out.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    main()
