"""Builds small throwaway ontology folders for the tests."""

from collections.abc import Callable
from pathlib import Path

import pytest

from obo_validator.models import Issue
from obo_validator.registry import Registry
from obo_validator.validator import Validator

PREFIX = "TEST"
FILE_NAME = "Test.obo"

HEADER = """format-version: 1.2
data-version: 1.0
date: 07:12:2026 12:00
saved-by: biogrid_team
default-namespace: biogrid_ontologies
synonymtypedef: abbreviation "Abbreviated Representation of the Term" EXACT
"""

ROOT_TERM = """
[Term]
id: TEST:0000001
name: Root
def: "The root term." [BIOGRID:curators]
"""

CHILD_TERM = """
[Term]
id: TEST:0000002
name: Child
is_a: TEST:0000001 ! Root
"""

VALID_BODY = ROOT_TERM + CHILD_TERM

REGISTRY = f"""
[[ontology]]
file = "{FILE_NAME}"
prefix = "{PREFIX}"
name = "Test Ontology"
"""


ValidateText = Callable[..., list[Issue]]


@pytest.fixture
def validate_text(tmp_path: Path) -> ValidateText:
    """Writes one ontology file (header plus body) and returns the issues found in it."""

    def run(body: str, header: str = HEADER, registry: str = REGISTRY) -> list[Issue]:
        (tmp_path / FILE_NAME).write_text(header + body, encoding="utf-8")
        registry_path = tmp_path / "ontologies.toml"
        registry_path.write_text(registry, encoding="utf-8")
        return Validator(tmp_path, Registry.load(registry_path)).validate()

    return run


def messages(issues: list[Issue]) -> list[str]:
    return [issue.message for issue in issues]
