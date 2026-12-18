"""The openai (Node) v3 recipe on the forms the fixture doesn't show, and tree-sitter edits."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from deprecify.migrate import apply, migrate
from deprecify.migrate.recipes.treeedits import Edit, apply_edits
from deprecify.verify.sandbox import TEXT

FIXTURE = Path(__file__).parent / "recipes" / "openai-node-v4" / "chat-app"
SPEC = os.environ.get("DEPRECIFY_OPENAI_SPEC", "")  # OpenAI's published spec, for the mock


def _run(tmp_path: Path, files: dict[str, str]):
    for name, body in files.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_bytes(body.encode("utf-8"))  # these bytes, \n on Windows too
    report = migrate(tmp_path, ["openai-node-v4"])
    return {c.file: c.after for c in report.changes}, [n.message for n in report.notes]


def test_edits_never_overlap_and_keep_the_rest():
    assert apply_edits(b"abcdef", [Edit(1, 2, "B"), Edit(4, 6, "")]) == b"aBcd"
    with pytest.raises(ValueError, match="overlapping"):
        apply_edits(b"abcdef", [Edit(1, 4, "x"), Edit(2, 3, "y")])


def test_namespaces_aliases_and_v4_files(tmp_path):
    after, _ = _run(tmp_path, {
        "a.mjs": 'import * as oa from "openai";\n'
                 "const c = new oa.OpenAIApi(new oa.Configuration({ apiKey: 'k' }));\n"
                 "await c.createModeration({ input: 'x' });\n",
        "b.ts": 'import { OpenAIApi as Api, Configuration as Conf } from "openai";\n'
                "const api = new Api(new Conf());\nexport const r = api.listModels();\n",
        "c.ts": 'import OpenAI from "openai";\nexport const c = new OpenAI();\n',
    })  # fmt: skip
    assert "const c = new oa.OpenAI({ apiKey: 'k' });" in after["a.mjs"]
    assert "c.moderations.create({ input: 'x' })" in after["a.mjs"]
    assert after["b.ts"].startswith('import OpenAI from "openai";\nconst api = new OpenAI();\n')
    assert "api.models.list()" in after["b.ts"]
    assert "c.ts" not in after  # already v4: nothing to do


def test_what_it_leaves_alone_says_why(tmp_path):
    head = 'const { Configuration, OpenAIApi } = require("openai");\n'
    after, notes = _run(tmp_path, {
        "shared.js": head + "export const configuration = new Configuration({ apiKey: 'k' });\n"
                            "const one = new OpenAIApi(configuration);\none.listModels();\n",
        "axios.js": head + "const two = new OpenAIApi(new Configuration({ baseOptions: {} }));\n"
                           "two.listModels();\n",
        "calls.js": head + "const api = new OpenAIApi(new Configuration());\n"
                           "api.createImageEdit(...args);\nasync function f() {\n  try {\n"
                           "    await api.createChatCompletion({});\n  } catch (e) {\n"
                           "    if (!e.response) throw e;\n"
                           "    console.log(e.response.headers);\n  }\n}\n",
    })  # fmt: skip
    assert "shared.js" not in after and "axios.js" not in after  # never half migrated
    assert any("made from configuration" in n for n in notes)
    assert any("(baseOptions)" in n for n in notes)
    assert sum("stays on v3 as a whole" in n for n in notes) == 2
    text = after["calls.js"]
    assert "api.chat.completions.create({})" in text and "api.createImageEdit(...args)" in text
    assert "if (!(e instanceof OpenAI.APIError)) throw e;" in text
    assert any("arguments are spread" in n for n in notes)
    assert any(n.startswith("e.response.headers:") for n in notes)


@pytest.mark.skipif(
    not os.environ.get("DEPRECIFY_NODE_TESTS") or not shutil.which("npm") or not SPEC,
    reason="set DEPRECIFY_NODE_TESTS=1 and DEPRECIFY_OPENAI_SPEC, with Node.js and npm",
)
def test_the_migrated_fixture_runs_on_the_new_client(tmp_path):
    """npm installs what the migration pinned; the code then runs against a mock of OpenAI's
    published API, and the TypeScript type-checks."""
    work = tmp_path / "repo"
    shutil.copytree(FIXTURE / "before", work)
    apply(migrate(work, ["openai-node-v4"]))
    npm = ["npm", "install", "--silent", "--no-audit", "--no-fund"]
    subprocess.run(npm, cwd=work, check=True)
    subprocess.run([*npm, "--no-save", "typescript@5", "@types/node"], cwd=work, check=True)
    mock = subprocess.Popen([sys.executable, "-m", "deprecify.mock.server", SPEC, "8766"])
    try:
        script = (
            'const c = await import("./src/client.js");'
            'const l = (await import("module")).createRequire(import.meta.url)("./src/legacy.cjs");'
            "console.log(JSON.stringify([typeof (await c.ask('hi')),"
            "(await c.models()).length >= 0,"
            "typeof (await l.complete('hi'))]));"
        )
        env = {
            **os.environ,
            "OPENAI_API_KEY": "sk-test",
            "OPENAI_BASE_URL": "http://127.0.0.1:8766/v1",
        }
        out = subprocess.run(["node", "--input-type=module", "-e", script], cwd=work, env=env,
                             capture_output=True, timeout=60, **TEXT)  # fmt: skip
        assert json.loads(out.stdout.strip().splitlines()[-1]) == ["string", True, "string"], (
            out.stderr
        )
    finally:
        mock.terminate()
    tsc = ["npx", "--no-install", "tsc", "--noEmit", "--strict", "--skipLibCheck",
           "--target", "es2022", "--module", "nodenext", "--moduleResolution", "nodenext",
           "src/types.ts"]  # fmt: skip
    assert subprocess.run(tsc, cwd=work).returncode == 0
