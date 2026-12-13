"""Run Deprecify's scanner over the benchmark corpus.

    uv run python benchmarks/run.py --workdir ~/deprecify-bench

Each repository in corpus.toml is fetched at its pinned commit (shallow, and
only the listed folders when `paths` is set) into WORKDIR/repos, then scanned.
Reports go to WORKDIR/results: one JSON report per repository, plus
summary.json and summary.md.

The cloned code is only parsed, never imported or run. Git hooks and LFS
downloads are switched off while fetching.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
import tomllib
from collections import Counter
from pathlib import Path

from deprecify.scanner import scan

CORPUS = Path(__file__).with_name("corpus.toml")
GIT_ENV = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_LFS_SKIP_SMUDGE": "1"}


def git(*args: str, cwd: Path) -> str:
    result = subprocess.run(
        ["git", "-c", "core.hooksPath=/dev/null", *args],
        cwd=cwd,
        env=GIT_ENV,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def fetch(name: str, commit: str, paths: list[str], dest: Path) -> None:
    """Check out `commit` of github.com/`name` into `dest`, if it isn't there already."""
    if (dest / ".git").is_dir():
        try:
            if git("rev-parse", "HEAD", cwd=dest) == commit:
                return
        except subprocess.CalledProcessError:
            pass
    dest.mkdir(parents=True, exist_ok=True)
    git("init", "-q", cwd=dest)
    if "origin" in git("remote", cwd=dest).split():
        git("remote", "remove", "origin", cwd=dest)
    git("remote", "add", "origin", f"https://github.com/{name}.git", cwd=dest)
    if paths:
        git("sparse-checkout", "set", "--cone", *paths, cwd=dest)
    git("fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", commit, cwd=dest)
    git("checkout", "-q", "--force", "FETCH_HEAD", cwd=dest)


def summarise(name: str, report: dict, seconds: float) -> dict:
    kinds: Counter[str] = Counter()
    apis = []
    for usage in report["apis"]:
        apis.append(f"{usage['provider']} ({usage['ecosystem']})")
        kinds.update(site["kind"] for site in usage["call_sites"])
    return {
        "repo": name,
        "files": report["files_scanned"],
        "languages": report["languages"],
        "apis": apis,
        "sites": dict(kinds),
        "errors": len(report["errors"]),
        "seconds": round(seconds, 2),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--workdir", type=Path, required=True, help="Where to clone and report.")
    parser.add_argument("--only", help="Only repositories whose name contains this text.")
    args = parser.parse_args()

    repos = tomllib.loads(CORPUS.read_text(encoding="utf-8"))["repo"]
    if args.only:
        repos = [r for r in repos if args.only in r["name"]]
    results_dir = args.workdir / "results"
    results_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    for repo in repos:
        name, slug = repo["name"], repo["name"].replace("/", "__")
        dest = args.workdir / "repos" / slug
        try:
            fetch(name, repo["commit"], repo.get("paths", []), dest)
        except subprocess.CalledProcessError as exc:
            print(f"✗ {name}: fetch failed: {exc.stderr.strip()[:200]}")
            continue
        start = time.perf_counter()
        report = scan(dest).to_dict()
        seconds = time.perf_counter() - start
        report["root"] = name  # keep reports free of local paths
        (results_dir / f"{slug}.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
        row = summarise(name, report, seconds)
        rows.append(row)
        print(f"✓ {name}: {row['files']} files, {sum(row['sites'].values())} sites, {seconds:.1f}s")

    (results_dir / "summary.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    lines = [
        "| Repository | Files | Languages | APIs found | Sites | Errors | Seconds |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        languages = ", ".join(f"{n} {lang}" for lang, n in sorted(row["languages"].items()))
        sites = sum(row["sites"].values())
        lines.append(
            f"| {row['repo']} | {row['files']} | {languages} | {len(row['apis'])} | {sites} "
            f"| {row['errors']} | {row['seconds']} |"
        )
    (results_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nReports in {results_dir}")


if __name__ == "__main__":
    main()
