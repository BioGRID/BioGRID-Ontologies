"""The checks run against every ontology file, in report order."""

from obo_validator.checks.base import Check
from obo_validator.checks.header import HeaderCheck
from obo_validator.checks.references import ReferenceCheck
from obo_validator.checks.terms import TermCheck


def default_checks() -> list[Check]:
    return [HeaderCheck(), TermCheck(), ReferenceCheck()]


__all__ = ["Check", "HeaderCheck", "ReferenceCheck", "TermCheck", "default_checks"]
