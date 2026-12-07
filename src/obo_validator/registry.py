"""Loads ontologies.toml, the list of ontology files and their ID prefixes."""

import tomllib
from pathlib import Path

from obo_validator.constants import DEFAULT_ID_DIGITS
from obo_validator.models import OntologyEntry


class RegistryError(ValueError):
    """The registry file is missing, unreadable or inconsistent."""


class Registry:
    def __init__(self, entries: list[OntologyEntry]) -> None:
        self._entries = entries
        self._check_unique("file")
        self._check_unique("prefix")

    @classmethod
    def load(cls, path: Path) -> Registry:
        try:
            data = tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, tomllib.TOMLDecodeError) as error:
            raise RegistryError(f"{path}: {error}") from error

        entries = []
        for index, item in enumerate(data.get("ontology", []), start=1):
            try:
                entries.append(
                    OntologyEntry(
                        file=item["file"],
                        prefix=item["prefix"],
                        name=item["name"],
                        id_digits=item.get("id_digits", DEFAULT_ID_DIGITS),
                    )
                )
            except KeyError as error:
                raise RegistryError(f"{path}: ontology #{index} has no {error}") from error
        if not entries:
            raise RegistryError(f"{path}: lists no [[ontology]] entries")
        return cls(entries)

    @property
    def entries(self) -> list[OntologyEntry]:
        return list(self._entries)

    def _check_unique(self, attribute: str) -> None:
        seen: set[str] = set()
        for entry in self._entries:
            value = getattr(entry, attribute)
            if value in seen:
                raise RegistryError(f"{attribute} {value!r} is listed more than once")
            seen.add(value)
