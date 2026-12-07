"""Checks the links between terms: unique IDs, targets that exist, one root, no cycles."""

from obo_validator.checks.base import Check
from obo_validator.constants import (
    OBSOLETE_ONLY_TAGS,
    REFERENCE_PATTERN,
    RELATIONSHIP_PATTERN,
)
from obo_validator.models import Clause, Issue, OboDocument, OntologyEntry, Stanza


class ReferenceCheck(Check):
    def run(self, document: OboDocument, entry: OntologyEntry) -> list[Issue]:
        issues: list[Issue] = []
        terms = self._index_terms(document, issues)

        for term in terms.values():
            for clause in term.values("is_a"):
                issues.extend(self._check_reference(document, term, clause, clause.value, terms))
            for clause in term.values("relationship"):
                match = RELATIONSHIP_PATTERN.match(clause.value)
                if not match:
                    issues.append(
                        self.issue(document, clause.line, "relationship is not '<type> <id>'")
                    )
                    continue
                issues.extend(
                    self._check_reference(
                        document, term, clause, clause.value.split(" ", 1)[1], terms
                    )
                )
            for tag in OBSOLETE_ONLY_TAGS:
                for clause in term.values(tag):
                    issues.extend(
                        self._check_reference(document, term, clause, clause.value, terms)
                    )

        issues.extend(self._check_roots(document, terms))
        issues.extend(self._check_cycles(document, terms))
        return issues

    def _index_terms(self, document: OboDocument, issues: list[Issue]) -> dict[str, Stanza]:
        terms: dict[str, Stanza] = {}
        for term in document.terms():
            if term.id is None:
                continue
            if term.id in terms:
                issues.append(
                    self.issue(
                        document,
                        term.line,
                        f"id {term.id} is already used on line {terms[term.id].line}",
                    )
                )
                continue
            terms[term.id] = term

        active_names: dict[str, Stanza] = {}
        for term in terms.values():
            if term.is_obsolete or term.name is None:
                continue
            key = term.name.casefold()
            if key in active_names:
                issues.append(
                    self.issue(
                        document,
                        term.line,
                        f"name {term.name!r} is already used by {active_names[key].id}",
                    )
                )
            else:
                active_names[key] = term
        return terms

    def _check_reference(
        self,
        document: OboDocument,
        term: Stanza,
        clause: Clause,
        value: str,
        terms: dict[str, Stanza],
    ) -> list[Issue]:
        match = REFERENCE_PATTERN.match(value)
        if not match:
            return [self.issue(document, clause.line, f"{clause.tag} is not '<id> ! <name>'")]

        target_id = match["target"]
        target = terms.get(target_id)
        if target is None:
            return [
                self.issue(
                    document, clause.line, f"{clause.tag} points at unknown term {target_id}"
                )
            ]
        if target_id == term.id:
            return [self.issue(document, clause.line, f"{clause.tag} points at the term itself")]

        issues = []
        if target.is_obsolete:
            issues.append(
                self.issue(document, clause.line, f"{clause.tag} points at obsolete {target_id}")
            )
        comment = match["comment"]
        if comment is not None and comment != target.name:
            issues.append(
                self.issue(
                    document,
                    clause.line,
                    f"comment '! {comment}' does not match {target_id}'s name {target.name!r}",
                )
            )
        return issues

    def _check_roots(self, document: OboDocument, terms: dict[str, Stanza]) -> list[Issue]:
        roots = [t for t in terms.values() if not t.is_obsolete and not t.values("is_a")]
        if len(roots) == 1:
            return []
        if not roots:
            return [self.issue(document, None, "has no root term (every term has an is_a)")]
        others = ", ".join(t.id or "?" for t in roots[1:])
        return [
            self.issue(
                document,
                roots[1].line,
                f"has more than one root: {roots[0].id} and {others} have no is_a",
            )
        ]

    def _check_cycles(self, document: OboDocument, terms: dict[str, Stanza]) -> list[Issue]:
        parents = {
            term_id: [
                match["target"]
                for clause in term.values("is_a")
                if (match := REFERENCE_PATTERN.match(clause.value)) and match["target"] in terms
            ]
            for term_id, term in terms.items()
        }
        issues: list[Issue] = []
        finished: set[str] = set()
        for start in parents:
            if start in finished:
                continue
            # Depth-first walk up every is_a; a parent already on the path is a cycle.
            path: list[str] = [start]
            pending: list[list[str]] = [list(parents[start])]
            while path:
                if not pending[-1]:
                    finished.add(path.pop())
                    pending.pop()
                    continue
                parent = pending[-1].pop()
                if parent in path:
                    cycle = path[path.index(parent) :]
                    issues.append(
                        self.issue(
                            document,
                            terms[parent].line,
                            "is_a cycle: " + " -> ".join([*cycle, parent]),
                        )
                    )
                elif parent not in finished:
                    path.append(parent)
                    pending.append(list(parents[parent]))
        return issues
