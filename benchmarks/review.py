"""Turn benchmark reports into review sheets (run benchmarks/run.py first).

    uv run python benchmarks/review.py --workdir ~/deprecify-bench imports
    uv run python benchmarks/review.py --workdir ~/deprecify-bench sample
    uv run python benchmarks/review.py --workdir ~/deprecify-bench candidates

imports     Finds SDK import statements with plain regular expressions, which
            don't share code with the scanner, and lists where the two disagree.
sample      A random sample of recorded uses (fixed seed), with each source line,
            for a reviewer to mark correct or wrong: this measures precision.
candidates  Lines in SDK-importing files that the scanner did not record but that
            look like SDK calls, for a reviewer to mark as missed or not: this
            finds false negatives for recall.

Sheets are written as CSV to WORKDIR/review. Fill in the `verdict` column.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import re
from collections import defaultdict
from pathlib import Path

from deprecify.known_apis import match_import, match_java, match_npm_import

LANGUAGE = {
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".mts": "TypeScript",
    ".cts": "TypeScript",
    ".java": "Java",
}
SAMPLE_SIZE = {"Python": 100, "JavaScript/TypeScript": 80, "Java": 80}
PER_REPO_CAP = 15
# Method names too common to suggest an SDK call on their own.
GENERIC = {
    "get", "set", "list", "create", "update", "delete", "send", "build", "close", "run",
    "then", "catch", "finally", "map", "filter", "push", "append", "add", "put", "post",
    "json", "text", "data", "id", "name", "type", "value", "items", "keys", "values",
    "toString", "equals", "length", "size", "join", "split", "format", "info", "error",
    "debug", "warn", "log", "print", "write", "read", "open", "builder", "of", "from",
    "content", "message", "messages", "model", "models", "status", "result", "response",
}  # fmt: skip

PY_IMPORT = re.compile(r"^\s*(?:from\s+([\w.]+)\s+import\s+([\w\s,()*]+)|import\s+([\w.\s,]+))")
JS_IMPORT = re.compile(
    r"""(?:\bfrom\s*|\brequire\(\s*|\bimport\(\s*|^\s*import\s+)['"]([^'"]+)['"]"""
)
JAVA_IMPORT = re.compile(r"^\s*import\s+(?:static\s+)?([\w.]+?)(?:\.\*)?\s*;")


def group(language: str) -> str:
    return "JavaScript/TypeScript" if language in ("JavaScript", "TypeScript") else language


def load(workdir: Path) -> list[tuple[str, Path, dict]]:
    out = []
    for path in sorted((workdir / "results").glob("*__*.json")):
        report = json.loads(path.read_text(encoding="utf-8"))
        out.append((report["root"], workdir / "repos" / path.stem, report))
    return out


def lines_of(path: Path) -> list[str]:
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return []


def grep_imports(path: Path) -> list[tuple[int, str]]:
    """(line, provider) for every SDK import a regular expression can see."""
    found = []
    suffix = path.suffix
    for number, line in enumerate(lines_of(path), 1):
        if suffix == ".py":
            match = PY_IMPORT.match(line)
            if not match:
                continue
            if match.group(1):
                module, names = match.group(1), match.group(2)
                api = match_import(module)
                if api is None:  # from google import genai
                    for name in re.findall(r"\w+", names):
                        api = api or match_import(f"{module}.{name}")
                apis = [api]
            else:
                apis = [match_import(m.split(" as ")[0].strip()) for m in match.group(3).split(",")]
        elif suffix == ".java":
            match = JAVA_IMPORT.match(line)
            apis = [match_java(match.group(1))] if match else []
        else:
            apis = [match_npm_import(spec) for spec in JS_IMPORT.findall(line)]
        for api in apis:
            if api is not None:
                found.append((number, api.provider))
    return found


def cmd_imports(workdir: Path, out: Path) -> None:
    rows = []
    totals = defaultdict(lambda: [0, 0, 0])  # language: [grep files, scanner files, both]
    for repo, root, report in load(workdir):
        scanned = defaultdict(set)  # file -> providers with a recorded import
        for usage in report["apis"]:
            for site in usage["call_sites"]:
                if site["kind"] == "import":
                    scanned[site["file"]].add(usage["provider"])
        files = {p for p in root.rglob("*") if p.suffix in LANGUAGE and p.is_file()}
        reported = {root / f for f in scanned}
        for path in sorted(files | reported):
            rel = str(path.relative_to(root))
            if rel.endswith((".d.ts", ".d.mts", ".d.cts")) or ".min." in rel:
                continue
            if any(
                part in {"node_modules", "dist", "build", "target", ".venv"} for part in path.parts
            ):
                continue
            grep = {provider for _, provider in grep_imports(path)}
            mine = scanned.get(rel, set())
            if not grep and not mine:
                continue
            language = group(LANGUAGE[path.suffix])
            totals[language][0] += bool(grep)
            totals[language][1] += bool(mine)
            totals[language][2] += bool(grep & mine)
            if grep != mine:
                rows.append([repo, rel, " ".join(sorted(grep)), " ".join(sorted(mine)), ""])
    write(out / "imports.csv", ["repo", "file", "grep", "scanner", "verdict"], rows)
    for language, (g, s, both) in sorted(totals.items()):
        print(f"{language}: grep finds SDK imports in {g} files, scanner in {s}, both in {both}")
    print(f"{len(rows)} files disagree -> {out / 'imports.csv'}")


def cmd_sample(workdir: Path, out: Path, seed: int = 20261213) -> None:
    pools = defaultdict(list)
    for repo, root, report in load(workdir):
        for usage in report["apis"]:
            for site in usage["call_sites"]:
                if site["kind"] == "import":
                    continue
                language = group(LANGUAGE.get(Path(site["file"]).suffix, "Python"))
                pools[language].append((repo, root, usage["provider"], site))
    rows = []
    rng = random.Random(seed)
    for language, pool in sorted(pools.items()):
        rng.shuffle(pool)
        per_repo = defaultdict(int)
        picked = []
        for item in pool:
            if per_repo[item[0]] < PER_REPO_CAP:
                per_repo[item[0]] += 1
                picked.append(item)
            if len(picked) == SAMPLE_SIZE.get(language, 50):
                break
        for repo, root, provider, site in picked:
            source = lines_of(root / site["file"])
            text = source[site["line"] - 1].strip() if site["line"] <= len(source) else ""
            row = [language, repo, site["file"], site["line"], provider, site["kind"]]
            rows.append([*row, site["symbol"], text[:160], ""])
        print(f"{language}: {len(pool)} uses recorded, {len(picked)} sampled")
    header = ["language", "repo", "file", "line", "provider", "kind", "symbol", "source", "verdict"]
    write(out / f"precision_sample_{seed}.csv", header, rows)


def cmd_candidates(workdir: Path, out: Path) -> None:
    reports = load(workdir)
    vocabulary = defaultdict(set)  # (provider, ecosystem) -> distinctive member names
    for _, _, report in reports:
        for usage in report["apis"]:
            key = (usage["provider"], usage["ecosystem"])
            for site in usage["call_sites"]:
                if site["kind"] in ("call", "reference"):
                    for part in re.findall(r"[A-Za-z_]\w*", site["symbol"].split(" ")[-1]):
                        if part not in GENERIC and len(part) > 3:
                            vocabulary[key].add(part)
    rows = []
    for repo, root, report in reports:
        recorded = defaultdict(set)
        imported = defaultdict(set)
        for usage in report["apis"]:
            key = (usage["provider"], usage["ecosystem"])
            for site in usage["call_sites"]:
                recorded[site["file"]].add(site["line"])
                if site["kind"] == "import":
                    imported[site["file"]].add(key)
        for rel, keys in sorted(imported.items()):
            words = set().union(*(vocabulary[k] for k in keys)) - {"OpenAI", "Stripe"}
            if not words:
                continue
            alternatives = "|".join(sorted(map(re.escape, words)))
            pattern = re.compile(rf"\.({alternatives})\b")
            for number, line in enumerate(lines_of(root / rel), 1):
                stripped = line.strip()
                if number in recorded[rel] or stripped.startswith(("#", "//", "*", "import ")):
                    continue
                if stripped.startswith((".", ")", "]")) and any(
                    number - 20 <= seen < number for seen in recorded[rel]
                ):
                    continue  # the next line of a multi-line call that was recorded
                if pattern.search(line) and "(" in line:
                    providers = " ".join(sorted(p for p, _ in keys))
                    rows.append([repo, rel, number, providers, stripped[:160], ""])
    header = ["repo", "file", "line", "providers", "source", "verdict"]
    write(out / "recall_candidates.csv", header, rows)
    print(f"{len(rows)} candidate missed uses -> {out / 'recall_candidates.csv'}")


def write(path: Path, header: list[str], rows: list[list]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--workdir", type=Path, required=True)
    parser.add_argument("command", choices=["imports", "sample", "candidates"])
    parser.add_argument("--seed", type=int, default=20261213, help="Sample seed.")
    args = parser.parse_args()
    out = args.workdir / "review"
    if args.command == "sample":
        cmd_sample(args.workdir, out, args.seed)
    else:
        {"imports": cmd_imports, "candidates": cmd_candidates}[args.command](args.workdir, out)


if __name__ == "__main__":
    main()
