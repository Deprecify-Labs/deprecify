"""Uses that need another file: JavaScript modules that export a client, and Java's own
factory methods that return one."""

from pathlib import Path

from deprecify.scanner import scan


def _calls(root: Path) -> set[tuple[str, int, str]]:
    report = scan(root)
    return {
        (s.file, s.line, s.symbol) for u in report.apis for s in u.call_sites if s.kind == "call"
    }


def _write(root: Path, files: dict[str, str]) -> Path:
    for name, body in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(body, encoding="utf-8")
    return root


def test_javascript_clients_exported_from_another_module(tmp_path):
    calls = _calls(_write(tmp_path, {
        "src/openai.ts": 'import OpenAI from "openai";\nexport const client = new OpenAI();\n'
                         "export default client;\n",
        "src/lib/index.js": 'const Anthropic = require("@anthropic-ai/sdk");\n'
                            "module.exports = new Anthropic();\n",
        "src/again.ts": 'export { client as ai } from "./openai";\n'
                        'import { client } from "./openai";\nexport const shared = client;\n',
        "src/use.ts": 'import { client } from "./openai.js";\nimport ai from "./openai";\n'
                      'import { shared } from "./again";\n'
                      "client.models.list();\nai.files.list();\nshared.batches.list();\n",
        "src/use.cjs": 'const claude = require("./lib");\nconst { client } = require("./openai");\n'
                       "claude.messages.create({});\nclient.models.retrieve('m');\n",
        "src/plain.ts": 'export const client = { models: { list() {} } };\n',
        "src/other.ts": 'import { client } from "./plain";\nclient.models.list();\n',
    }))  # fmt: skip
    assert ("src/use.ts", 4, "openai().models.list") in calls
    assert ("src/use.ts", 5, "openai().files.list") in calls
    assert ("src/use.ts", 6, "openai().batches.list") in calls  # through a re-export
    assert ("src/use.cjs", 3, "@anthropic-ai/sdk().messages.create") in calls
    assert ("src/use.cjs", 4, "openai().models.retrieve") in calls
    assert not any(file == "src/other.ts" for file, _, _ in calls)  # not an SDK object


def test_java_factory_methods_of_the_projects_own_classes(tmp_path):
    head = "import com.amazonaws.services.s3.AmazonS3;\n"
    calls = _calls(_write(tmp_path, {
        "app/Clients.java": "package app;\n" + head + "import com.amazonaws.services.s3."
            "AmazonS3ClientBuilder;\npublic class Clients {\n"
            "  public static AmazonS3 s3() { return AmazonS3ClientBuilder.defaultClient(); }\n"
            "  AmazonS3 mine() { return s3(); }\n"
            "  void own() { s3().deleteBucket(\"b\"); this.mine().listBuckets(); }\n}\n",
        "app/Job.java": "package app;\npublic class Job {\n"
            "  void run() { Clients.s3().deleteObject(\"b\", \"k\");"
            " new Clients().mine().listBuckets(); }\n"
            "  void shadow(Object Clients) { Clients.toString(); }\n}\n",
        "other/Elsewhere.java": "package other;\nimport app.Clients;\nimport app.*;\n"
            "class Elsewhere { void go() { Clients.s3().getObjectAsString(\"b\", \"k\"); } }\n",
    }))  # fmt: skip
    s3 = "com.amazonaws.services.s3.AmazonS3()"
    assert ("app/Job.java", 3, f"{s3}.deleteObject") in calls
    assert ("app/Job.java", 3, f"{s3}.listBuckets") in calls
    assert ("app/Clients.java", 7, f"{s3}.deleteBucket") in calls  # unqualified
    assert ("app/Clients.java", 7, f"{s3}.listBuckets") in calls  # this.mine()
    assert ("other/Elsewhere.java", 4, f"{s3}.getObjectAsString") in calls  # imported
    assert not any(line == 6 and file == "app/Clients.java" for file, line, _ in calls)  # s3()
    assert not any(line == 4 and file == "app/Job.java" for file, line, _ in calls)  # a variable
