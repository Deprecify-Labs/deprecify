"""Scan the Explore page's public repositories and write the results for the website.

Each repository is pinned to a commit in tools/explore.toml. This fetches that commit alone (no
history), runs `deprecify check` on it, and writes website/public/explore/<name>.json plus an
index. No code is copied: only file paths, line numbers and the SDK names or model IDs found.

    uv run python tools/explore.py            # scan the pinned commits
    uv run python tools/explore.py --latest   # move each pin to the newest commit first
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import tempfile
import time
import tomllib
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
LIST = ROOT / "tools/explore.toml"
OUT = ROOT / "website/public/explore"
TEXT = {"text": True, "encoding": "utf-8", "errors": "replace"}

TESTS = re.compile(
    r"(^|/)([\w-]*[_-])?(tests?|__tests__|spec|specs|testing|e2e)(/|$)"  # a test folder
    r"|(^|/|[-_.])(tests?|spec)([-_.][^/]*)?$"  # or a test file: test_x.py, x_test.go, x.test.ts
    r"|(^|/)conftest\.py$"
)
JAVA_TEST = re.compile(r"[a-z0-9]Tests?\.(java|kt)$")  # Java's convention: ChatModelTest.java
EXAMPLES = re.compile(
    r"(^|/)(examples?|samples?|sample_apps|demos?|cookbooks?|notebooks?"
    r"|quickstarts?|tutorials?|templates?)(/|$)",
    re.I,
)
DOCS = re.compile(r"(^|/)(docs?|documentation|website|site)(/|$)", re.I)


def area(path: str) -> str:
    """Where a place sits: in the project's own code, its tests, its examples or its docs."""
    if TESTS.search(path.lower()) or JAVA_TEST.search(path):
        return "tests"
    if EXAMPLES.search(path):
        return "examples"
    if DOCS.search(path):
        return "docs"
    return "code"


def git(*args: str, cwd: Path | None = None, tries: int = 1) -> str:
    """Run git; network commands get a few tries, since GitHub sometimes drops a connection."""
    for attempt in range(1, tries + 1):
        done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, **TEXT)
        if done.returncode == 0:
            return done.stdout
        if attempt < tries:
            time.sleep(5 * attempt)
    raise SystemExit(f"git {' '.join(args)} failed: {done.stderr.strip()}")


def latest(repo: str) -> str:
    return git("ls-remote", f"https://github.com/{repo}.git", "HEAD", tries=3).split()[0]


def fetch(repo: str, commit: str, into: Path) -> str:
    """Check out one commit, without history. Returns its commit date (ISO 8601)."""
    git("init", "-q", str(into))
    git("remote", "add", "origin", f"https://github.com/{repo}.git", cwd=into)
    git("fetch", "-q", "--depth", "1", "origin", commit, cwd=into, tries=3)
    git("-c", "advice.detachedHead=false", "checkout", "-q", "FETCH_HEAD", cwd=into)
    return git("show", "-s", "--format=%cI", "HEAD", cwd=into).strip()


def check(folder: Path) -> dict:
    exe = shutil.which("deprecify")
    if not exe:
        raise SystemExit("deprecify isn't on PATH: run this with `uv run`.")
    done = subprocess.run([exe, "check", str(folder), "--json"], capture_output=True, **TEXT)
    if done.returncode not in (0, 1):
        raise SystemExit(f"deprecify check failed on {folder}:\n{done.stderr}")
    return json.loads(done.stdout)


def report(entry: dict, commit: str, committed: str, result: dict, version: str) -> dict:
    findings = []
    for f in result["findings"]:
        sites = [{**s, "area": area(s["file"])} for s in f["sites"]]
        keep = (
            "id",
            "provider",
            "title",
            "kind",
            "sunset",
            "bucket",
            "replacement",
            "source",
            "notes",
        )
        findings.append(
            {**{k: f.get(k) for k in keep}, "pinned": f.get("pinned") or {}, "sites": sites}
        )
    return {
        "repo": entry["repo"],
        "about": entry["about"],
        "archived": entry.get("archived", False),
        "commit": commit,
        "committed": committed,
        "scanned": result["as_of"],
        "deprecify": version,
        "data_from": result.get("data_from"),
        "deprecations_checked": result.get("deprecations_checked"),
        "files_scanned": result["files_scanned"],
        "languages": result["languages"],
        "unread": len(result.get("errors") or []),
        "findings": findings,
    }


def summary(data: dict) -> dict:
    """The card on the Explore page: counts by deadline, and how many are in its own code."""
    buckets: dict[str, int] = {}
    in_code = 0
    for f in data["findings"]:
        buckets[f["bucket"]] = buckets.get(f["bucket"], 0) + 1
        in_code += any(s["area"] == "code" for s in f["sites"])
    upcoming = sorted(
        f["sunset"] for f in data["findings"] if f["sunset"] and f["bucket"] != "overdue"
    )
    places = {}
    for f in data["findings"]:
        for s in f["sites"]:
            places[s["area"]] = places.get(s["area"], 0) + 1
    keep = (
        "repo",
        "about",
        "archived",
        "commit",
        "committed",
        "scanned",
        "files_scanned",
        "languages",
    )
    return {
        **{k: data[k] for k in keep},
        "slug": slug(data["repo"]),
        "deprecations": len(data["findings"]),
        "in_code": in_code,
        "buckets": buckets,
        "places": places,
        "next": upcoming[0] if upcoming else None,
    }


def slug(repo: str) -> str:
    return repo.replace("/", "--").lower()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--latest", action="store_true", help="move each pin to the newest commit")
    parser.add_argument("--only", action="append", default=[], help="scan only this repository")
    parser.add_argument(
        "--reindex",
        action="store_true",
        help="only re-sort places into areas, and rebuild the index",
    )
    args = parser.parse_args()
    listing = tomllib.loads(LIST.read_text(encoding="utf-8"))
    repos = listing["repo"]
    if args.latest:
        text = LIST.read_text(encoding="utf-8")
        for entry in repos:
            new = latest(entry["repo"])
            text = text.replace(f'commit = "{entry["commit"]}"', f'commit = "{new}"')
            entry["commit"] = new
        LIST.write_text(text, encoding="utf-8")
    version = subprocess.run([shutil.which("deprecify") or "deprecify", "--version"],
                             capture_output=True, **TEXT).stdout.split()[-1]  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    for entry in repos:
        if args.reindex or (args.only and entry["repo"] not in args.only):
            continue
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / PurePosixPath(entry["repo"]).name
            committed = fetch(entry["repo"], entry["commit"], folder)
            data = report(entry, entry["commit"], committed, check(folder), version)
        target = OUT / f"{slug(entry['repo'])}.json"
        target.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(
            f"{entry['repo']}: {len(data['findings'])} deprecations, {data['files_scanned']} files"
        )
    cards = []
    for entry in repos:
        path = OUT / f"{slug(entry['repo'])}.json"
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if args.reindex:  # the rules in area() changed: apply them to the reports as they are
            for finding in data["findings"]:
                for site in finding["sites"]:
                    site["area"] = area(site["file"])
            path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        cards.append(summary(data))
    index = {"updated": datetime.now(UTC).date().isoformat(), "repos": cards}
    (OUT / "index.json").write_text(
        json.dumps(index, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
