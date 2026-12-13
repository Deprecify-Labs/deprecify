from pathlib import Path

from deprecify.scanner.manifests import parse_requirement, read_pyproject, read_requirements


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
    path.write_text("stripe==7.0.0\n\n-e .\nopenai>=1\n")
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
        'cohere = { version = "^5.0" }\n'
    )
    names = {(d.name, d.specifier) for d in read_pyproject(path, tmp_path)}
    assert names == {("stripe", ">=5"), ("openai", ">=1"), ("twilio", "^8.0"), ("cohere", "^5.0")}
