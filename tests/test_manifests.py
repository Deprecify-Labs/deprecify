from pathlib import Path

from deprecify.scanner.manifests import (
    is_manifest,
    parse_requirement,
    read_manifests,
    read_pyproject,
    read_requirements,
)


def test_parse_requirement_variants():
    assert parse_requirement("stripe==7.0.0") == ("stripe", "==7.0.0")
    assert parse_requirement("openai>=1.0,<2  # comment") == ("openai", ">=1.0,<2")
    assert parse_requirement("slack_sdk[optional]~=3.0") == ("slack_sdk", "~=3.0")
    assert parse_requirement("twilio; python_version>'3.8'") == ("twilio", "")
    assert parse_requirement("-r other.txt") is None
    assert parse_requirement("# just a comment") is None
    assert parse_requirement("") is None


def test_read_requirements(tmp_path: Path):
    path = tmp_path / "requirements.txt"
    path.write_text("stripe==7.0.0\n\n-e .\nopenai>=1\n", encoding="utf-8")
    deps = read_requirements(path, tmp_path)
    assert [(d.name, d.specifier, d.source) for d in deps] == [
        ("stripe", "==7.0.0", "requirements.txt"),
        ("openai", ">=1", "requirements.txt"),
    ]


def test_read_pyproject_pep621_and_poetry(tmp_path: Path):
    path = tmp_path / "pyproject.toml"
    path.write_text(
        '[project]\ndependencies = ["stripe>=5"]\n'
        '[project.optional-dependencies]\nai = ["openai>=1"]\n'
        '[tool.poetry.dependencies]\npython = "^3.11"\ntwilio = "^8.0"\n'
        'cohere = { version = "^5.0" }\n',
        encoding="utf-8",
    )
    names = {(d.name, d.specifier) for d in read_pyproject(path, tmp_path)}
    assert names == {("stripe", ">=5"), ("openai", ">=1"), ("twilio", "^8.0"), ("cohere", "^5.0")}


def test_pyproject_dependency_groups_and_poetry_groups(tmp_path: Path):
    path = tmp_path / "pyproject.toml"
    path.write_text(
        '[dependency-groups]\ndev = ["anthropic>=0.40", {include-group = "x"}]\n'
        '[tool.poetry.group.ai.dependencies]\ngroq = "*"\n',
        encoding="utf-8",
    )
    names = {(d.name, d.specifier) for d in read_pyproject(path, tmp_path)}
    assert names == {("anthropic", ">=0.40"), ("groq", "")}


def test_every_manifest_and_lockfile_format(tmp_path: Path):
    (tmp_path / "requirements").mkdir()
    files = {
        "requirements/base.txt": "stripe==7.0.0\n",
        "setup.cfg": "[options]\ninstall_requires =\n    openai>=1.0\n"
        "[options.extras_require]\nai =\n    cohere\n",
        "setup.py": "from setuptools import setup\n"
        "setup(name='x', install_requires=['twilio>=8'], extras_require={'mail': ['resend']})\n",
        "Pipfile": '[packages]\nslack-sdk = "*"\n[dev-packages]\nboto3 = {version = ">=1.34"}\n',
        "uv.lock": '[[package]]\nname = "openai"\nversion = "1.54.0"\n',
        "poetry.lock": '[[package]]\nname = "stripe"\nversion = "7.0.0"\n',
        "Pipfile.lock": '{"default": {"slack-sdk": {"version": "==3.33.0"}}, "develop": {}}',
    }
    paths = []
    for name, content in files.items():
        path = tmp_path / name
        path.write_text(content, encoding="utf-8")
        assert is_manifest(path), name
        paths.append(path)
    assert not is_manifest(tmp_path / "notes.txt")

    deps, errors = read_manifests(tmp_path, paths)
    assert errors == []
    found = {(d.name, d.specifier, d.source, d.locked) for d in deps}
    assert found == {
        ("stripe", "==7.0.0", "requirements/base.txt", False),
        ("openai", ">=1.0", "setup.cfg", False),
        ("cohere", "", "setup.cfg", False),
        ("twilio", ">=8", "setup.py", False),
        ("resend", "", "setup.py", False),
        ("slack-sdk", "", "Pipfile", False),
        ("boto3", ">=1.34", "Pipfile", False),
        ("openai", "==1.54.0", "uv.lock", True),
        ("stripe", "==7.0.0", "poetry.lock", True),
        ("slack-sdk", "==3.33.0", "Pipfile.lock", True),
    }


def test_setup_py_is_never_executed(tmp_path: Path):
    path = tmp_path / "setup.py"
    marker = tmp_path / "ran"
    path.write_text(
        f"open({str(marker)!r}, 'w')\n"
        "from setuptools import setup\n"
        "setup(install_requires=['stripe'])\n",
        encoding="utf-8",
    )
    deps, errors = read_manifests(tmp_path, [path])
    assert [d.name for d in deps] == ["stripe"] and errors == []
    assert not marker.exists()


def test_broken_manifests_are_reported_not_fatal(tmp_path: Path):
    bad = {"pyproject.toml": "[project\n", "Pipfile.lock": "{not json", "setup.py": "setup(\n"}
    paths = []
    for name, content in bad.items():
        (tmp_path / name).write_text(content, encoding="utf-8")
        paths.append(tmp_path / name)
    deps, errors = read_manifests(tmp_path, paths)
    assert deps == [] and len(errors) == 3


def _read(root: Path, name: str, text: str):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    assert is_manifest(path)
    deps, errors = read_manifests(root, [path])
    assert errors == []
    return [(d.name, d.specifier, d.locked, d.ecosystem) for d in deps]


def test_package_json(tmp_path: Path):
    deps = _read(
        tmp_path,
        "package.json",
        '{"name": "app", "dependencies": {"openai": "^4.20.0"},'
        ' "devDependencies": {"@types/node": "20"}, "peerDependencies": {"stripe": ">=14"}}',
    )
    assert deps == [
        ("openai", "^4.20.0", False, "npm"),
        ("@types/node", "20", False, "npm"),
        ("stripe", ">=14", False, "npm"),
    ]


def test_package_lock_v3_and_v1(tmp_path: Path):
    v3 = _read(
        tmp_path,
        "package-lock.json",
        '{"lockfileVersion": 3, "packages": {"": {"name": "app"},'
        ' "node_modules/openai": {"version": "4.20.1"},'
        ' "node_modules/a/node_modules/@anthropic-ai/sdk": {"version": "0.20.0"}}}',
    )
    assert v3 == [
        ("openai", "==4.20.1", True, "npm"),
        ("@anthropic-ai/sdk", "==0.20.0", True, "npm"),
    ]
    v1 = _read(
        tmp_path / "old",
        "npm-shrinkwrap.json",
        '{"lockfileVersion": 1, "dependencies": {"stripe": {"version": "8.0.0",'
        ' "dependencies": {"qs": {"version": "6.0.0"}}}}}',
    )
    assert ("stripe", "==8.0.0", True, "npm") in v1 and ("qs", "==6.0.0", True, "npm") in v1


def test_yarn_lock_classic_and_berry(tmp_path: Path):
    classic = _read(
        tmp_path,
        "yarn.lock",
        "# yarn lockfile v1\n\n"
        'openai@^4.0.0, openai@^4.20.0:\n  version "4.20.1"\n  resolved "https://x"\n\n'
        '"@anthropic-ai/sdk@^0.20.0":\n  version "0.20.0"\n',
    )
    assert classic == [
        ("openai", "==4.20.1", True, "npm"),
        ("@anthropic-ai/sdk", "==0.20.0", True, "npm"),
    ]
    berry = _read(
        tmp_path / "berry",
        "yarn.lock",
        '__metadata:\n  version: 8\n\n"stripe@npm:^14.0.0":\n  version: 14.5.0\n',
    )
    assert berry == [("stripe", "==14.5.0", True, "npm")]


def test_pnpm_lock_versions(tmp_path: Path):
    deps = _read(
        tmp_path,
        "pnpm-lock.yaml",
        "lockfileVersion: '9.0'\n\nimporters:\n  .:\n    dependencies:\n"
        "      openai:\n        specifier: ^4.0.0\n        version: 4.20.1\n\n"
        "packages:\n\n"
        "  openai@4.20.1:\n    resolution: {integrity: sha512-x}\n\n"
        "  '@anthropic-ai/sdk@0.20.0(zod@3.22.4)':\n    resolution: {}\n\n"
        "  /stripe/14.5.0:\n    resolution: {}\n\n"
        "  /@slack/web-api@7.0.0_debug@4.0.0:\n    resolution: {}\n",
    )
    assert deps == [
        ("openai", "==4.20.1", True, "npm"),
        ("@anthropic-ai/sdk", "==0.20.0", True, "npm"),
        ("stripe", "==14.5.0", True, "npm"),
        ("@slack/web-api", "==7.0.0", True, "npm"),
    ]


def test_pom_xml_with_properties_and_dependency_management(tmp_path: Path):
    deps = _read(
        tmp_path,
        "pom.xml",
        '<?xml version="1.0"?>\n'
        '<project xmlns="http://maven.apache.org/POM/4.0.0">\n'
        "  <version>1.0.0</version>\n"
        "  <properties><stripe.version>24.0.0</stripe.version>"
        "<aws.version>2.25.0</aws.version></properties>\n"
        "  <dependencyManagement><dependencies><dependency>\n"
        "    <groupId>software.amazon.awssdk</groupId><artifactId>bom</artifactId>"
        "<version>${aws.version}</version><type>pom</type><scope>import</scope>\n"
        "  </dependency></dependencies></dependencyManagement>\n"
        "  <dependencies>\n"
        "    <dependency><groupId>com.stripe</groupId><artifactId>stripe-java</artifactId>"
        "<version>${stripe.version}</version></dependency>\n"
        "    <dependency><groupId>software.amazon.awssdk</groupId>"
        "<artifactId>s3</artifactId></dependency>\n"
        "  </dependencies>\n"
        "</project>\n",
    )
    assert deps == [
        ("software.amazon.awssdk:bom", "2.25.0", False, "maven"),
        ("com.stripe:stripe-java", "24.0.0", False, "maven"),
        ("software.amazon.awssdk:s3", "", False, "maven"),
    ]


def test_pom_with_entity_declarations_is_refused(tmp_path: Path):
    path = tmp_path / "pom.xml"
    path.write_text(
        '<!DOCTYPE p [<!ENTITY x SYSTEM "file:///etc/passwd">]><project>&x;</project>',
        encoding="utf-8",
    )
    deps, errors = read_manifests(tmp_path, [path])
    assert deps == [] and "entity declarations" in errors[0]


def test_gradle_groovy_kotlin_and_map_forms(tmp_path: Path):
    groovy = _read(
        tmp_path,
        "build.gradle",
        "dependencies {\n"
        "  implementation 'com.stripe:stripe-java:24.0.0'\n"
        "  implementation platform('software.amazon.awssdk:bom:2.25.0')\n"
        "  implementation group: 'com.twilio.sdk', name: 'twilio', version: '10.0.0'\n"
        "  // implementation 'com.openai:openai-java:0.1.0'\n"
        '  testImplementation "org.junit.jupiter:junit-jupiter:$junitVersion"\n'
        "}\n",
    )
    assert groovy == [
        ("com.stripe:stripe-java", "24.0.0", False, "maven"),
        ("software.amazon.awssdk:bom", "2.25.0", False, "maven"),
        ("com.twilio.sdk:twilio", "10.0.0", False, "maven"),
        ("org.junit.jupiter:junit-jupiter", "$junitVersion", False, "maven"),
    ]
    kotlin = _read(
        tmp_path / "app",
        "build.gradle.kts",
        'plugins { id("org.springframework.boot") version "3.2.0" }\n'
        'dependencies { implementation("com.openai:openai-java:0.30.0") }\n',
    )
    assert kotlin == [("com.openai:openai-java", "0.30.0", False, "maven")]


def test_gradle_version_catalog_and_lockfile(tmp_path: Path):
    catalog = _read(
        tmp_path,
        "gradle/libs.versions.toml",
        '[versions]\nopenai = "0.30.0"\n\n[libraries]\n'
        'openai = { module = "com.openai:openai-java", version.ref = "openai" }\n'
        'stripe = { group = "com.stripe", name = "stripe-java", version = "24.0.0" }\n'
        'twilio = "com.twilio.sdk:twilio:10.0.0"\n',
    )
    assert catalog == [
        ("com.openai:openai-java", "0.30.0", False, "maven"),
        ("com.stripe:stripe-java", "24.0.0", False, "maven"),
        ("com.twilio.sdk:twilio", "10.0.0", False, "maven"),
    ]
    lock = _read(
        tmp_path,
        "gradle.lockfile",
        "# This is a Gradle generated file\n"
        "com.openai:openai-java:0.30.1=compileClasspath,runtimeClasspath\n"
        "empty=annotationProcessor\n",
    )
    assert lock == [("com.openai:openai-java", "==0.30.1", True, "maven")]
