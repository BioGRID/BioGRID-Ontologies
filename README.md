# BioGRID-Ontologies

OBO 1.2 ontologies maintained by BioGRID for use in BioGRID applications and tools, including BioGRID ORCA, which downloads them from the `main` branch.

| File | Prefix | Ontology |
| --- | --- | --- |
| `BioGRIDChemicalActions.obo` | `BIOGRID_CHEMACTION` | Chemical actions |
| `BioGRIDChemicalRelationships.obo` | `BIOGRID_CHEMREL` | Chemical relationships |
| `BioGRIDExperimentalSystems.obo` | `BIOGRID_SYSTEM` | Experimental systems |
| `BioGRIDParticipantTags.obo` | `BIOGRID_PTAG` | Participant tags |
| `BioGRIDPhenotypeTypes.obo` | `BIOGRID_PTYPE` | Phenotype types |
| `BioGRIDPostTranslationalModificationIdentities.obo` | `BIOGRID_IDENT` | PTM identities |
| `BioGRIDPostTranslationalModificationRelationships.obo` | `BIOGRID_PTMREL` | PTM relationships |
| `BioGRIDPostTranslationalModifications.obo` | `BIOGRID_MOD` | Post-translational modifications |
| `BioGRIDSources.obo` | `BIOGRID_SOURCE` | Sources |
| `BioGRIDThroughput.obo` | `BIOGRID_TP` | Throughput |

## Editing the ontologies

The `.obo` files are the source of truth and are edited by hand. (They used to be generated from tab-delimited files; that tooling was removed in December 2026 and is in the git history.)

Other systems refer to terms by ID, so:

1. **Add a term** with the next unused ID in its file (the highest ID plus one), a `name`, and an `is_a` to its parent followed by `! <parent name>`. Give it a `def: "text" [BIOGRID:curators]` when you can.
2. **Never reuse, renumber or delete a term.** Retire it instead: remove its `is_a` lines and add `is_obsolete: true`, plus `replaced_by: <ID>` when one term replaces it (or `consider: <ID>` for each possible alternative).
3. **Rename a term** by editing its `name` in place, then update the `! <name>` comment on every `is_a` that points at it.
4. **Bump the header on every change**: raise `data-version` and set `date` to the current UTC time as `dd:MM:yyyy HH:mm`, zero-padded (`07:12:2026 14:05`).
5. **Add an ontology** by creating its `.obo` file with the same header lines as the others and a single root term, then listing it in `ontologies.toml`.
6. **Validate before committing** (see below). CI runs the same check on every push and pull request.

IDs are `<PREFIX>:<7 digits>`. `BIOGRID_SOURCE` uses 6 digits because its IDs were already in use when the rule was written; `ontologies.toml` records that.

## Validating

Requires [uv](https://docs.astral.sh/uv/).

```bash
make validate   # check every .obo file
make check      # validate, lint and run the validator's tests
```

The validator (`src/obo_validator/`) checks that each file is listed in `ontologies.toml` and parses as OBO 1.2, that the header is complete with a well-formed date, and that every term has a unique ID with the right prefix and digit count, a name not shared by another active term, and well-formed `def` and `synonym` lines. It also checks that every `is_a`, `relationship`, `replaced_by` and `consider` points at a term that exists, that `! name` comments match their target's name, that obsolete terms have no `is_a`, and that each file has a single root and no `is_a` cycles.
