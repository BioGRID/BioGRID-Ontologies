"""Checks the header: required tags, format version, date and synonym types."""

from datetime import datetime

from obo_validator.checks.base import Check
from obo_validator.constants import (
    DATE_FORMAT,
    DATE_PATTERN,
    FORMAT_VERSION,
    KNOWN_HEADER_TAGS,
    REQUIRED_HEADER_TAGS,
    SYNONYMTYPEDEF_PATTERN,
)
from obo_validator.models import Issue, OboDocument, OntologyEntry


class HeaderCheck(Check):
    def run(self, document: OboDocument, entry: OntologyEntry) -> list[Issue]:
        issues: list[Issue] = []

        for clause in document.header:
            if clause.tag not in KNOWN_HEADER_TAGS:
                issues.append(
                    self.issue(document, clause.line, f"unknown header tag {clause.tag!r}")
                )

        for tag in REQUIRED_HEADER_TAGS:
            clauses = document.header_values(tag)
            if not clauses:
                issues.append(self.issue(document, None, f"header has no {tag!r}"))
            elif len(clauses) > 1:
                issues.append(self.issue(document, clauses[1].line, f"header repeats {tag!r}"))

        for clause in document.header_values("format-version"):
            if clause.value != FORMAT_VERSION:
                issues.append(
                    self.issue(
                        document,
                        clause.line,
                        f"format-version is {clause.value!r}, expected {FORMAT_VERSION!r}",
                    )
                )

        for clause in document.header_values("date"):
            issues.extend(self._check_date(document, clause.line, clause.value))

        for clause in document.header_values("synonymtypedef"):
            if not SYNONYMTYPEDEF_PATTERN.match(clause.value):
                issues.append(
                    self.issue(
                        document, clause.line, f"synonymtypedef is malformed: {clause.value!r}"
                    )
                )

        return issues

    def _check_date(self, document: OboDocument, line: int, value: str) -> list[Issue]:
        expected = "dd:MM:yyyy HH:mm, zero-padded"
        if not DATE_PATTERN.match(value):
            return [self.issue(document, line, f"date {value!r} is not {expected}")]
        try:
            datetime.strptime(value, DATE_FORMAT)
        except ValueError:
            return [self.issue(document, line, f"date {value!r} is not a real date and time")]
        return []
