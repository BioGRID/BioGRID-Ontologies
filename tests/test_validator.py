from pathlib import Path

import pytest

from obo_validator.cli import EXIT_BAD_REGISTRY, EXIT_ISSUES, EXIT_OK, main
from obo_validator.registry import Registry, RegistryError
from tests.conftest import FILE_NAME, HEADER, REGISTRY, VALID_BODY, ValidateText, messages


def test_unlisted_obo_file(validate_text: ValidateText, tmp_path: Path) -> None:
    (tmp_path / "Extra.obo").write_text(HEADER + VALID_BODY, encoding="utf-8")
    assert "is not listed in the registry (ontologies.toml)" in messages(validate_text(VALID_BODY))


def test_listed_file_missing(validate_text: ValidateText) -> None:
    registry = REGISTRY + '\n[[ontology]]\nfile = "Gone.obo"\nprefix = "GONE"\nname = "Gone"\n'
    assert "is listed in the registry but does not exist" in messages(
        validate_text(VALID_BODY, registry=registry)
    )


def test_unparseable_line(validate_text: ValidateText) -> None:
    found = messages(validate_text(VALID_BODY + "this is not a clause\n"))
    assert "is not a 'tag: value' line: 'this is not a clause'" in found


def test_trailing_whitespace(validate_text: ValidateText) -> None:
    assert "has trailing whitespace" in messages(validate_text(VALID_BODY + "name: Child \n"))


def test_registry_rejects_duplicate_prefix(tmp_path: Path) -> None:
    path = tmp_path / "ontologies.toml"
    path.write_text(REGISTRY + REGISTRY.replace(FILE_NAME, "Other.obo"), encoding="utf-8")
    with pytest.raises(RegistryError, match="prefix 'TEST' is listed more than once"):
        Registry.load(path)


def test_cli_exit_codes(tmp_path: Path) -> None:
    (tmp_path / "ontologies.toml").write_text(REGISTRY, encoding="utf-8")
    (tmp_path / FILE_NAME).write_text(HEADER + VALID_BODY, encoding="utf-8")
    assert main(["--root", str(tmp_path)]) == EXIT_OK

    (tmp_path / FILE_NAME).write_text(HEADER + VALID_BODY + "bad line\n", encoding="utf-8")
    assert main(["--root", str(tmp_path)]) == EXIT_ISSUES

    assert main(["--root", str(tmp_path / "missing")]) == EXIT_BAD_REGISTRY
