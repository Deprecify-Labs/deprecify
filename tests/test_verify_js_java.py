"""Verifying JavaScript and Java migrations: which toolchain runs, what its reports say,
and labels by the lines the tests ran. The Docker tests at the end are opt-in."""

import json
import os
import shutil
from pathlib import Path

import pytest

from deprecify.migrate import FileChange, migrate
from deprecify.verify import BROKEN, REVIEW, VERIFIED, Docker, java_tools, node_tools, plans, verify
from deprecify.verify.model import label
from deprecify.verify.reports import istanbul, jacoco, jest, junit, lcov
from deprecify.verify.runner import Run

ASK = 'const OpenAI = require("openai");\nconst MODEL = "gpt-4o";\n\nfunction request(q) {\n' \
      '  return { model: MODEL, messages: [{ role: "user", content: q }] };\n}\n\n' \
      "module.exports = { request };\n"  # fmt: skip
STORE = Path(__file__).parent / "recipes" / "aws-java-sdk-s3-v2" / "gradle-app" / "before"


def _write(root: Path, files: dict[str, str]) -> Path:
    for name, body in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(body, encoding="utf-8")
    return root


def test_the_node_toolchain_follows_the_project(tmp_path):
    pkg = {"devDependencies": {"vitest": "^3"}, "engines": {"node": ">=20.11"}}
    root = _write(tmp_path, {"package.json": json.dumps(pkg), "pnpm-lock.yaml": ""})
    tools = node_tools.plan(root)
    assert (tools.runner, tools.image) == ("vitest", "node:20-bookworm-slim")
    assert "corepack pnpm install --frozen-lockfile" in tools.setup()
    assert "--coverage" not in tools.test()  # no @vitest/coverage-v8: not measured, and said
    _write(
        tmp_path, {".nvmrc": "v24.1.0\n", "package.json": '{"scripts": {"test": "node --test"}}'}
    )
    tools = node_tools.plan(root)
    assert (tools.runner, tools.image) == ("node", "node:24-bookworm-slim")
    assert "--test-reporter=junit" in tools.test()
    _write(tmp_path, {"package.json": '{"scripts": {"test": "echo none"}}'})
    assert node_tools.plan(root) is None


def test_the_java_toolchain_and_the_choice_between_them(tmp_path):
    root = _write(tmp_path, {"src/test/java/AppTest.java": "class AppTest {}\n",
                             "build.gradle": "", "gradlew": "",
                             "gradle/wrapper/gradle-wrapper.properties":
                                 "distributionUrl=https://services.gradle.org/gradle-7.6-bin.zip\n",
                             "package.json": '{"devDependencies": {"jest": "^30"}}'})  # fmt: skip
    tools = java_tools.plan(root, tmp_path / "cache")
    assert (tools.runner, tools.image) == ("Gradle", "eclipse-temurin:17-jdk")
    assert "./gradlew --no-daemon --offline -q test" in tools.test()
    assert plans.choose(root, ["App.java", "B.java", "x.js"], tmp_path).kind == "java"
    assert plans.choose(root, ["a.js", "b.ts", "App.java"], tmp_path).kind == "node"
    (root / "pom.xml").write_text("<project/>", encoding="utf-8")
    tools = java_tools.plan(root, tmp_path / "cache")
    assert tools.runner == "Maven" and "surefire:test -Dtest=DeprecifyPlaceholder" in tools.setup()


def test_the_report_readers(tmp_path):
    (tmp_path / "junit.xml").write_text(
        '<testsuites><testsuite><testcase classname="a" name="ok"/><testcase classname="a" '
        'name="bad"><failure/></testcase></testsuite></testsuites>',
        encoding="utf-8",
    )
    assert junit([tmp_path / "junit.xml"]) == {"a::ok": "passed", "a::bad": "failed"}
    assert junit([tmp_path / "missing.xml"]) is None
    (tmp_path / "jest.json").write_text(json.dumps({"testResults": [{
        "name": f"{tmp_path}/test/a.test.js",
        "assertionResults": [{"fullName": "works", "status": "passed"},
                             {"fullName": "later", "status": "pending"}]}]}),
        encoding="utf-8")  # fmt: skip
    assert jest(tmp_path / "jest.json", tmp_path) == {
        "test/a.test.js::works": "passed", "test/a.test.js::later": "skipped"}  # fmt: skip
    (tmp_path / "cov.json").write_text(json.dumps({"/work/src/a.js": {
        "statementMap": {"0": {"start": {"line": 1}, "end": {"line": 1}},
                         "1": {"start": {"line": 3}, "end": {"line": 4}}},
        "s": {"0": 1, "1": 0}}}), encoding="utf-8")  # fmt: skip
    assert istanbul(tmp_path / "cov.json", tmp_path) == ({"src/a.js": {1}}, {"src/a.js": {1, 3, 4}})
    (tmp_path / "lcov.info").write_text(
        "SF:/work/src/b.js\nDA:2,1\nDA:5,0\nend_of_record\n", encoding="utf-8"
    )
    assert lcov(tmp_path / "lcov.info", tmp_path) == ({"src/b.js": {2}}, {"src/b.js": {2, 5}})
    _write(tmp_path, {"src/main/java/app/S.java": "", "jacoco.xml":
        '<report><package name="app"><sourcefile name="S.java"><line nr="7" mi="0" ci="2"/>'
        '<line nr="9" mi="3" ci="0"/></sourcefile></package></report>'})  # fmt: skip
    found = jacoco(tmp_path / "jacoco.xml", tmp_path, ["src/main/java"])
    assert found == ({"src/main/java/app/S.java": {7}}, {"src/main/java/app/S.java": {7, 9}})


def test_labels_by_the_lines_the_tests_ran():
    change = FileChange("src/a.js", "a\nb\nc\n", "a\nB\nC\n", ["model-ids"])
    ran = Run({"t::x": "passed"}, {"src/a.js": {2}}, measured={"src/a.js": {2, 3}})
    assert label(change, ran, (".js",)).reason == "nothing newly fails, but no test ran line 3"
    ran.executed["src/a.js"].add(3)
    assert label(change, ran, (".js",)).label == VERIFIED
    assert "wasn't measured" in label(change, Run({"t::x": "passed"}), (".js",)).reason
    assert label(change, ran, (".py",)).reason == "the tests that ran are for other code"


DOCKER = pytest.mark.skipif(
    not os.environ.get("DEPRECIFY_DOCKER_TESTS") or not shutil.which("docker"),
    reason="set DEPRECIFY_DOCKER_TESTS=1, with Docker running",
)


def _jest(root: Path, assertion: str) -> Path:
    pkg = {
        "private": True,
        "dependencies": {"openai": "^6.0.0"},
        "devDependencies": {"jest": "^30.5.2"},
        "overrides": {"@babel/core": "7.29.19"},
    }  # 7.29.20 names an unpublished helper
    test = f'const {{ request }} = require("../src/ask");\ntest("t", () => {{ {assertion} }});\n'
    return _write(
        root, {"package.json": json.dumps(pkg), "src/ask.js": ASK, "test/ask.test.js": test}
    )


@DOCKER
@pytest.mark.parametrize(("assertion", "expected"), [
    ('expect(request("hi").messages[0].content).toBe("hi");', VERIFIED),
    ('expect(request("hi").model).toBe("gpt-4o");', BROKEN),
])  # fmt: skip
def test_jest_runs_in_the_sandbox(tmp_path, assertion, expected):
    report = migrate(_jest(tmp_path, assertion), ["model-ids"])
    result = verify(report, Docker(Path.home() / ".cache" / "deprecify" / "uv"))
    assert result.before.outcomes == {"test/ask.test.js::t": "passed"}, result.error
    if expected == VERIFIED:
        assert [x.label for x in result.labels] == [VERIFIED]
    else:
        assert result.broken == {"model-ids": {"test/ask.test.js::t"}} and not result.kept.changes


@DOCKER
@pytest.mark.parametrize("build", ["maven", "gradle"])
def test_java_runs_in_the_sandbox_with_line_coverage(tmp_path, build):
    root = tmp_path / build
    shutil.copytree(STORE, root)
    junit5 = "org.junit.jupiter:junit-jupiter:5.11.4"
    test = ("package app;\nimport org.junit.jupiter.api.Test;\n"
            "class UploaderTest {\n  @Test void builds() { new Uploader(); }\n}\n")  # fmt: skip
    _write(root, {"src/test/java/app/UploaderTest.java": test})
    if build == "maven":
        (root / "build.gradle").unlink()
        shutil.copy(STORE.parent.parent / "maven-app" / "before" / "pom.xml", root / "pom.xml")
        pom = (root / "pom.xml").read_text(encoding="utf-8").replace("</dependencies>", (
            "<dependency><groupId>org.junit.jupiter</groupId><artifactId>junit-jupiter</artifactId>"
            "<version>5.11.4</version><scope>test</scope></dependency></dependencies>"
            "<build><plugins><plugin><artifactId>maven-surefire-plugin</artifactId>"
            "<version>3.5.2</version></plugin></plugins></build>"))  # fmt: skip
        (root / "pom.xml").write_text(pom, encoding="utf-8")
    else:
        (root / "build.gradle").write_text(
            "plugins { id 'java' }\nrepositories { mavenCentral() }\ndependencies {\n"
            "  implementation 'com.amazonaws:aws-java-sdk-s3:1.12.797'\n"
            f"  testImplementation '{junit5}'\n"
            "  testRuntimeOnly 'org.junit.platform:junit-platform-launcher'\n}\n"
            "test { useJUnitPlatform() }\n",
            encoding="utf-8",
        )
    report = migrate(root, ["aws-java-sdk-s3-v2"])
    result = verify(report, Docker(Path.home() / ".cache" / "deprecify" / "uv"))
    assert list(result.before.outcomes.values()) == ["passed"], result.error  # builds / builds()
    assert result.after.outcomes == result.before.outcomes  # 1.x constructors keep us-east-1
    labels = {x.file: x for x in result.labels}
    uploader = labels["src/main/java/app/Uploader.java"]
    assert uploader.label == REVIEW and uploader.reason.startswith(
        "nothing newly fails, but no test ran line"
    )
