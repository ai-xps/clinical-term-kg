# Data card — synthetic ACS terminology

## Motivation

Teach terminology engineering, release lifecycle, qualifiers, mappings, and graph-assisted retrieval without licensing risk or patient data.

## Composition

| Release | Kind | Effective time | Concepts (approx.) |
| --- | --- | --- | --- |
| `synthetic-acs-2026.12.0` | Snapshot | 20261211 | ~35 |
| `synthetic-acs-2026.12.1` | Delta | 20261218 | Same clinical scope; one inactivation + REPLACED_BY |

Tables (RF2-shaped, tab-separated): concepts, descriptions, language reference set, relationships, association reference set, mappings.

Module: `ctkg-module-acs`. Licence: CC0-1.0. Product header: `synthetic-clinical-term-kg`.

## Collection process

Hand-authored teaching concepts. No extraction from licensed terminology releases. No patient notes.

## Preprocessing

Importer validates headers, rejects SNOMED-shaped identifiers, loads stated relationships, runs SHACL, derives an inferred graph offline, writes a schema-validated projection.

## Uses

- Competency-question tests.
- Normalisation and qualifier preservation.
- Platform `TerminologyPath` beside Northmere claim paths.
- Lexical / vector / terminology comparison reports.

## Distribution

The source is public at [clinical-term-kg](https://github.com/ai-xps/clinical-term-kg). This is not a hosted terminology service, and it is not for patient care.

## Maintenance

Codes are never reused. New clinical scope requires a new release id and an updated data card. Licensed content requires the licence-gate ADR first.

## Limitations

- One chest-pain slice; no procedure, substance, or organism axis.
- Single teaching annotator for evaluation labels.
- Not clinically validated.
