# BioGRID-Ontologies

BioGRID's own OBO 1.2 ontologies, one `.obo` file each, edited by hand. This is its own git repo (default branch `main`) inside the BioGRID-ORCA workspace; see the root `CLAUDE.md` one level up.

## Who reads these files

ORCA downloads each file from `https://raw.githubusercontent.com/BioGRID/BioGRID-Ontologies/main/<file>`, using the URLs seeded in `../biogrid-orca-database/changelog/1.1.0/0024-seed-ontologies.sql`. Renaming or removing a file, or changing a prefix, breaks that seed: change both together. Legacy BioGRID and ORCA refer to terms by ID, so term IDs are permanent.

## Editing rules

Follow the rules under "Editing the ontologies" in `README.md`: next unused ID, never reuse or delete (obsolete with `is_obsolete: true` and `replaced_by`/`consider`, no `is_a`), keep `! name` comments in step with names, and bump `data-version` and the UTC `date` (`dd:MM:yyyy HH:mm`, zero-padded) in every file you change. Don't change existing term IDs, including `BIOGRID_SOURCE`'s 6-digit ones.

## Validator

Python 3.15, uv, pytest and Ruff, the same stack as `biogrid-orca-cli`. Standard library only at runtime.

| Path | Purpose |
| --- | --- |
| `ontologies.toml` | Registry: every `.obo` file, its prefix, ORCA name and optional `id_digits` (default 7). |
| `src/obo_validator/parser.py` | Reads a file into an `OboDocument` (`models.py`), reporting unreadable lines. |
| `src/obo_validator/checks/` | One `Check` class per concern: `header.py`, `terms.py` (each stanza alone), `references.py` (links between terms). Register a new check in `checks/__init__.py`. |
| `src/obo_validator/constants.py` | Format rules: required and known tags, patterns for dates, `def`, `synonym`. |
| `src/obo_validator/validator.py`, `cli.py` | Runs every check over every registered file; `validate-obo` exits 1 on problems, 2 on a bad registry. |
| `tests/` | pytest, one file per check module, using the `validate_text` fixture in `conftest.py`. |

```bash
make validate   # uv run validate-obo
make check      # validate, ruff format --check, ruff check, pytest
make format     # ruff format and fix
```

CI (`.github/workflows/ci.yml`) runs `make check`'s steps on every push to `main` and every pull request.
