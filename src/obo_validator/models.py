"""Plain data types shared by the parser, the checks and the validator."""

from dataclasses import dataclass, field
from pathlib import Path

from obo_validator.constants import DEFAULT_ID_DIGITS, STANZA_TERM


@dataclass(frozen=True)
class Issue:
    """One problem found in a file. line is None when it applies to the whole file."""

    path: Path
    line: int | None
    message: str

    def __str__(self) -> str:
        location = f"{self.path}:{self.line}" if self.line is not None else str(self.path)
        return f"{location}: {self.message}"


@dataclass(frozen=True)
class Clause:
    """A single "tag: value" line."""

    tag: str
    value: str
    line: int


@dataclass
class Stanza:
    """A [Term] or [Typedef] block and its clauses, in file order."""

    kind: str
    line: int
    clauses: list[Clause] = field(default_factory=list)

    def values(self, tag: str) -> list[Clause]:
        return [clause for clause in self.clauses if clause.tag == tag]

    def first(self, tag: str) -> Clause | None:
        matches = self.values(tag)
        return matches[0] if matches else None

    @property
    def id(self) -> str | None:
        clause = self.first("id")
        return clause.value if clause else None

    @property
    def name(self) -> str | None:
        clause = self.first("name")
        return clause.value if clause else None

    @property
    def is_obsolete(self) -> bool:
        clause = self.first("is_obsolete")
        return clause is not None and clause.value == "true"


@dataclass
class OboDocument:
    """A parsed OBO file: its header clauses and its stanzas."""

    path: Path
    header: list[Clause] = field(default_factory=list)
    stanzas: list[Stanza] = field(default_factory=list)

    def header_values(self, tag: str) -> list[Clause]:
        return [clause for clause in self.header if clause.tag == tag]

    def terms(self) -> list[Stanza]:
        return [stanza for stanza in self.stanzas if stanza.kind == STANZA_TERM]


@dataclass(frozen=True)
class OntologyEntry:
    """One ontology from the registry (ontologies.toml)."""

    file: str
    prefix: str
    name: str
    id_digits: int = DEFAULT_ID_DIGITS
