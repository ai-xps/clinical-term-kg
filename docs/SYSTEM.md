# System guide — clinical-term-kg

**Not clinically validated. Do not use for patient care.**

## Role

Terminology authority for Segment 1 of the Healthcare Intelligence Platform. Meaning, releases, validation, and normalisation live here. Search, abstention, citations, and the text baseline live in [healthcare-intel-platform](https://github.com/ai-xps/healthcare-intel-platform). Join via a schema-validated projection; neither package imports the other. A local checkout may still place the folders side by side so projection scripts can read both trees.

## Runtime path

```mermaid
flowchart LR
  tsv[RF2_shaped_TSV] --> importer
  turtle[OWL_Turtle] --> checker
  importer --> release[TerminologyRelease]
  checker --> inferred[InferredGraph]
  release --> normaliser
  release --> projection
  projection --> hip[HIP_GraphStore]
```

1. `import_snapshot` + `apply_delta` load `data/synthetic/`.
2. SHACL validates the ontology; the lite checker derives STEMI ⊑ ACS.
3. `ctkg-project` writes `data/projections/synthetic-acs-2026.12.1.json`.
4. HIP loads that file after Northmere seed; `TerminologyPath` sits beside claim paths.
5. FastAPI exposes closed lookup/normalise routes. ECL/SPARQL require explicit flags.

## Commands

```bash
make install
make test
make project
make demo
make serve   # http://127.0.0.1:8001/health
```

## Safety invariants

- Product header `synthetic-clinical-term-kg`, licence `CC0-1.0`.
- Importer rejects `http://snomed.info/sct` and SCTID-shaped ids.
- Every response: `clinical_use: false`, `validation: not_clinically_validated`.
- Terminology paths do not enter HIP fusion and do not choose the quote.
- Axioms are not probabilities.

## Flags

| Env | Default | Effect |
| --- | --- | --- |
| `CTKG_ENABLE_ECL` | false | Mount `POST /ecl` |
| `CTKG_ENABLE_SPARQL` | false | Mount `POST /sparql` (allowlist only) |
| `CTKG_API_KEY` | unset | When set, require `X-API-Key` |

See [THREAT_NOTE.md](THREAT_NOTE.md).
