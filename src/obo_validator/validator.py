"""Runs every check over every ontology file the registry lists."""

from pathlib import Path

from obo_validator.checks import Check, default_checks
from obo_validator.models import Issue
from obo_validator.parser import OboParser
from obo_validator.registry import Registry

OBO_GLOB = "*.obo"


class Validator:
    def __init__(
        self,
        root: Path,
        registry: Registry,
        parser: OboParser | None = None,
        checks: list[Check] | None = None,
    ) -> None:
        self._root = root
        self._registry = registry
        self._parser = parser or OboParser()
        self._checks = checks if checks is not None else default_checks()

    def validate(self) -> list[Issue]:
        issues = self._check_registry_matches_files()
        for entry in self._registry.entries:
            path = self._root / entry.file
            if not path.is_file():
                continue
            document, parse_issues = self._parser.parse(path)
            issues.extend(parse_issues)
            for check in self._checks:
                issues.extend(check.run(document, entry))
        return issues

    def _check_registry_matches_files(self) -> list[Issue]:
        listed = {entry.file for entry in self._registry.entries}
        on_disk = {path.name for path in self._root.glob(OBO_GLOB)}
        issues = [
            Issue(self._root / name, None, "is listed in the registry but does not exist")
            for name in sorted(listed - on_disk)
        ]
        issues.extend(
            Issue(self._root / name, None, "is not listed in the registry (ontologies.toml)")
            for name in sorted(on_disk - listed)
        )
        return issues
