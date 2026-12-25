"""Links in the documents lead somewhere: to a file, and to a heading that exists. PyPI shows the
README too, so its links to this repository are whole addresses."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
RAW = "https://raw.githubusercontent.com/Deprecify-Labs/deprecify/main/"
BLOB = re.compile(r"https://github\.com/Deprecify-Labs/deprecify/(?:blob|tree)/main/")
PAGES = ["README.md", "CHANGELOG.md", "CONTRIBUTING.md", "ROADMAP.md", "SECURITY.md",
         "benchmarks/RESULTS.md", "docs/ARCHITECTURE.md", "docs/GUIDE.md", "docs/LIMITATIONS.md",
         "docs/brand/README.md", "docs/brand/social/README.md", "website/README.md"]  # fmt: skip
_CODE = re.compile(r"^```.*?^```", re.M | re.S)
_LINK = re.compile(r"\]\(<?([^)\s>]+)>?\)|\b(?:href|src)=\"([^\"]+)\"")


def anchors(path: Path) -> set[str]:
    """The names GitHub gives to the headings of a page."""
    found: dict[str, int] = {}
    names = set()
    for title in re.findall(r"^#+ (.+)$", _CODE.sub("", path.read_text(encoding="utf-8")), re.M):
        plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", title).lower().strip()
        name = re.sub(r"[^\w\- ]", "", plain).replace(" ", "-")
        count = found[name] = found.get(name, -1) + 1
        names.add(f"{name}-{count}" if count else name)
    return names


@pytest.mark.parametrize("page", PAGES)
def test_every_link_leads_somewhere(page):
    here = ROOT / page
    text = _CODE.sub("", here.read_text(encoding="utf-8"))
    lost = []
    for link in (a or b for a, b in _LINK.findall(text)):
        base, target = here.parent, link
        if BLOB.match(link) or link.startswith(RAW):
            base, target = ROOT, BLOB.sub("", link).removeprefix(RAW)
        elif re.match(r"[a-z]+:", link):
            continue  # another site
        elif page == "README.md" and not link.startswith("#"):
            lost.append(f"{link} (needs its whole address: PyPI shows this page too)")
            continue
        file, _, heading = target.partition("#")
        at = base / file if file else here
        if not at.exists() or (heading and at.suffix == ".md" and heading not in anchors(at)):
            lost.append(link)
    assert not lost, f"{page} links to what isn't there: {lost}"
