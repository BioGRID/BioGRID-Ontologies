"""Checks each stanza on its own: tags, ID format, definitions and synonyms."""

import re

from obo_validator.checks.base import Check
from obo_validator.constants import (
    BOOLEAN_VALUES,
    DEF_PATTERN,
    ID_DIGITS,
    KNOWN_STANZAS,
    KNOWN_TERM_TAGS,
    OBSOLETE_ONLY_TAGS,
    RELATION_TAGS,
    SINGLE_VALUE_TERM_TAGS,
    STANZA_TERM,
    SYNONYM_PATTERN,
    SYNONYMTYPEDEF_PATTERN,
)
from obo_validator.models import Issue, OboDocument, OntologyEntry, Stanza


class TermCheck(Check):
    def run(self, document: OboDocument, entry: OntologyEntry) -> list[Issue]:
        issues: list[Issue] = []
        id_pattern = re.compile(rf"^{re.escape(entry.prefix)}:\d{{{ID_DIGITS}}}$")
        synonym_types = self._declared_synonym_types(document)

        for stanza in document.stanzas:
            if stanza.kind not in KNOWN_STANZAS:
                issues.append(self.issue(document, stanza.line, f"unknown stanza [{stanza.kind}]"))
                continue
            if stanza.kind != STANZA_TERM:
                continue
            issues.extend(self._check_term(document, stanza, id_pattern, entry, synonym_types))

        return issues

    def _check_term(
        self,
        document: OboDocument,
        term: Stanza,
        id_pattern: re.Pattern[str],
        entry: OntologyEntry,
        synonym_types: set[str],
    ) -> list[Issue]:
        issues: list[Issue] = []

        for clause in term.clauses:
            if clause.tag not in KNOWN_TERM_TAGS:
                issues.append(self.issue(document, clause.line, f"unknown term tag {clause.tag!r}"))

        for tag in ("id", "name"):
            if not term.values(tag):
                issues.append(self.issue(document, term.line, f"term has no {tag!r}"))
        for tag in SINGLE_VALUE_TERM_TAGS:
            extra = term.values(tag)[1:]
            if extra:
                issues.append(self.issue(document, extra[0].line, f"term repeats {tag!r}"))

        id_clause = term.first("id")
        if id_clause and not id_pattern.match(id_clause.value):
            issues.append(
                self.issue(
                    document,
                    id_clause.line,
                    f"id {id_clause.value!r} is not {entry.prefix}:<{ID_DIGITS} digits>",
                )
            )

        for clause in term.values("def"):
            if not DEF_PATTERN.match(clause.value):
                issues.append(self.issue(document, clause.line, 'def is not "text" [xrefs]'))

        for clause in term.values("synonym"):
            match = SYNONYM_PATTERN.match(clause.value)
            if not match:
                issues.append(
                    self.issue(document, clause.line, 'synonym is not "text" SCOPE [TYPE] [xrefs]')
                )
            elif match["type"] and match["type"] not in synonym_types:
                issues.append(
                    self.issue(
                        document,
                        clause.line,
                        f"synonym type {match['type']!r} has no synonymtypedef in the header",
                    )
                )

        for clause in term.values("is_obsolete"):
            if clause.value not in BOOLEAN_VALUES:
                issues.append(
                    self.issue(document, clause.line, "is_obsolete must be 'true' or 'false'")
                )

        if term.is_obsolete:
            for tag in RELATION_TAGS:
                for clause in term.values(tag):
                    issues.append(
                        self.issue(document, clause.line, f"an obsolete term cannot have {tag}")
                    )
        else:
            for tag in OBSOLETE_ONLY_TAGS:
                for clause in term.values(tag):
                    issues.append(
                        self.issue(document, clause.line, f"{tag} is only for obsolete terms")
                    )

        return issues

    @staticmethod
    def _declared_synonym_types(document: OboDocument) -> set[str]:
        names = set()
        for clause in document.header_values("synonymtypedef"):
            match = SYNONYMTYPEDEF_PATTERN.match(clause.value)
            if match:
                names.add(match["name"])
        return names
