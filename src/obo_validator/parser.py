"""Reads an OBO 1.2 file into an OboDocument, reporting lines it cannot read."""

import re
from pathlib import Path

from obo_validator.models import Clause, Issue, OboDocument, Stanza

_STANZA_HEADER = re.compile(r"^\[(?P<kind>[A-Za-z]+)\]$")
_CLAUSE = re.compile(r"^(?P<tag>[A-Za-z0-9_-]+): (?P<value>.*)$")
_COMMENT_PREFIX = "!"


class OboParser:
    """Line-based OBO reader. Keeps going after a bad line so every problem is reported."""

    def parse(self, path: Path) -> tuple[OboDocument, list[Issue]]:
        document = OboDocument(path=path)
        issues: list[Issue] = []
        current: Stanza | None = None

        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as error:
            return document, [Issue(path, None, f"is not valid UTF-8: {error}")]

        if text and not text.endswith("\n"):
            issues.append(Issue(path, None, "does not end with a newline"))

        for number, raw in enumerate(text.splitlines(), start=1):
            if raw != raw.rstrip():
                issues.append(Issue(path, number, "has trailing whitespace"))
            line = raw.strip()
            if not line or line.startswith(_COMMENT_PREFIX):
                continue

            stanza_match = _STANZA_HEADER.match(line)
            if stanza_match:
                current = Stanza(kind=stanza_match["kind"], line=number)
                document.stanzas.append(current)
                continue

            clause_match = _CLAUSE.match(line)
            if not clause_match or not clause_match["value"].strip():
                issues.append(Issue(path, number, f"is not a 'tag: value' line: {line!r}"))
                continue

            clause = Clause(tag=clause_match["tag"], value=clause_match["value"], line=number)
            if current is None:
                document.header.append(clause)
            else:
                current.clauses.append(clause)

        return document, issues
