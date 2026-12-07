"""The interface every check implements."""

from abc import ABC, abstractmethod

from obo_validator.models import Issue, OboDocument, OntologyEntry


class Check(ABC):
    """Inspects one parsed document and returns the problems it finds."""

    @abstractmethod
    def run(self, document: OboDocument, entry: OntologyEntry) -> list[Issue]: ...

    @staticmethod
    def issue(document: OboDocument, line: int | None, message: str) -> Issue:
        return Issue(document.path, line, message)
