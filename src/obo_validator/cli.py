"""Command line entry point: validate-obo [--root DIR] [--registry FILE]."""

import argparse
import sys
from pathlib import Path

from obo_validator.registry import Registry, RegistryError
from obo_validator.validator import Validator

DEFAULT_ROOT = Path()
DEFAULT_REGISTRY_NAME = "ontologies.toml"

EXIT_OK = 0
EXIT_ISSUES = 1
EXIT_BAD_REGISTRY = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="validate-obo",
        description="Check the BioGRID OBO files for syntax and consistency errors.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=DEFAULT_ROOT,
        help="folder holding the .obo files (default: current folder)",
    )
    parser.add_argument(
        "--registry",
        type=Path,
        default=None,
        help=f"registry of ontology files (default: <root>/{DEFAULT_REGISTRY_NAME})",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    registry_path = args.registry or args.root / DEFAULT_REGISTRY_NAME

    try:
        registry = Registry.load(registry_path)
    except RegistryError as error:
        sys.stderr.write(f"error: {error}\n")
        return EXIT_BAD_REGISTRY

    issues = Validator(args.root, registry).validate()
    for issue in issues:
        sys.stdout.write(f"{issue}\n")

    count = len(registry.entries)
    if issues:
        sys.stdout.write(f"\n{len(issues)} problem(s) in {count} ontology file(s).\n")
        return EXIT_ISSUES
    sys.stdout.write(f"All {count} ontology files are valid.\n")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
