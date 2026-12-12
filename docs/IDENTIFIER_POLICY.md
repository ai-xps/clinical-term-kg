# Identifier policy

## Concept IRIs

```
https://clinical-term-kg.local/id/synthetic-acs/{key}
```

Example: `https://clinical-term-kg.local/id/synthetic-acs/stemi`

Keys are lowercase kebab-case English labels chosen for teaching. They are not SCTIDs.

## Local codes

```
CTKG-ACS-NNNN
```

Four digits, zero-padded. Codes are never reused after inactivation. The retired duplicate in the delta keeps its code; the replacement keeps a different code.

## FHIR

| Field | Value |
| --- | --- |
| `Coding.system` | `https://clinical-term-kg.local/fhir/CodeSystem/synthetic-acs` |
| `CodeSystem.url` | same |
| `CodeSystem.content` | `complete` for this slice only |
| `Coding.code` | local code such as `CTKG-ACS-0003` |

There is no Patient resource. A later Observation may carry a CodeableConcept; this service does not create it.

## Ontology IRIs

| Role | IRI |
| --- | --- |
| Ontology | `https://clinical-term-kg.local/ontology/synthetic-acs` |
| Version 2026.12.0 | `https://clinical-term-kg.local/ontology/synthetic-acs/2026.12.0` |
| Version 2026.12.1 | `https://clinical-term-kg.local/ontology/synthetic-acs/2026.12.1` |

Version IRIs use `owl:versionIRI`.

## Rejection rules (tested)

The importer fails closed when it sees any of:

1. System or URI containing `http://snomed.info/sct`.
2. A token matching an SCTID pattern: 6–18 digits with no `CTKG-` prefix.
3. A description term marked as copied from a SNOMED release (header flag or source field).

Test name: `test_importer_rejects_snomed_uris_and_sctids`.
