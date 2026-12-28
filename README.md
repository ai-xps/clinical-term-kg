# Clinical terminology knowledge graph


Portfolio context: see the [AI-XPS Portfolio Capability Map](https://github.com/ai-xps/ai-engineering-bridge/blob/main/PORTFOLIO_CAPABILITY_MAP.md) for this repository's role, related engineering capabilities, reviewer evidence and current claim boundaries.

Expert Health Systems: this repository is the terminology authority for the synthetic ACS teaching slice. See [docs/expert-health-systems/README.md](docs/expert-health-systems/README.md).

Synthetic acute-coronary-syndrome terminology authority for Segment 1 of the Healthcare Intelligence Platform.

**Not clinically validated. Do not use for patient care. No SNOMED CT content. No patient data.**

This repository holds meaning, release metadata, validation, and normalisation. The sibling application [healthcare-intel-platform](https://github.com/ai-xps/healthcare-intel-platform) holds search, abstention, citations, and the lexical/vector baseline. They meet through a versioned projection that validates against [`schemas/hip_projection.schema.json`](schemas/hip_projection.schema.json). Neither package imports the other.

## Quick start

```bash
make install
make demo          # tests + project + health + sample normalise
make serve         # http://127.0.0.1:8001/health
```

Or manually:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q && ctkg-project
uvicorn ctkg.api:app --host 127.0.0.1 --port 8001
```

Closed API by default: `/health`, `/concepts`, `/concepts/{id}`, `POST /normalise`, `/releases/{id}`, `/mappings/accepted`. ECL and SPARQL stay off unless `CTKG_ENABLE_ECL` / `CTKG_ENABLE_SPARQL` are set. See [docs/THREAT_NOTE.md](docs/THREAT_NOTE.md) and [docs/SYSTEM.md](docs/SYSTEM.md).

**Reviewing this project?** Start with the [10-minute portfolio review](docs/PORTFOLIO_REVIEW.md).

## What it does

1. Imports an RF2-shaped synthetic snapshot and one inactivation delta.
2. Loads a versioned OWL Turtle ontology and checks SHACL shapes.
3. Keeps a stated graph for current lookup and a derived inferred graph for entailment tests.
4. Normalises surfaces with qualifiers (negation, temporality, severity, certainty, laterality) and writes an audit record.
5. Emits a JSON Schema projection for the Healthcare Intelligence Platform to load beside its Northmere claim graph.

## Safety

Every response carries `clinical_use: false` and `validation: not_clinically_validated`. The importer rejects `http://snomed.info/sct` and SCTID-shaped numeric identifiers. See [docs/LICENCE_GATE.md](docs/LICENCE_GATE.md) and [docs/IDENTIFIER_POLICY.md](docs/IDENTIFIER_POLICY.md).

## Docs

- [Scope](docs/SCOPE.md) · [Glossary](docs/GLOSSARY.md) · [Competency questions](docs/COMPETENCY_QUESTIONS.md)
- [Data card](docs/DATA_CARD.md) · [System card](docs/SYSTEM_CARD.md) · [ADRs](docs/adr/)
- [Sibling links](#sibling-projects)

## Sibling projects

These stay separate. None of them import the others.

- [healthcare-intel-platform](https://github.com/ai-xps/healthcare-intel-platform) — retrieval application. It loads the projection after schema validation.
- [ai-engineering-bridge](https://github.com/ai-xps/ai-engineering-bridge) — Segment 1 map. This repository is part of Segment 1, not a second application.
- [finetune-model-lab](https://github.com/ai-xps/finetune-model-lab) — policy behaviour (answer / abstain / refuse). This repository holds terminology facts.
- [ai-ds-learning](https://github.com/ai-xps/ai-ds-learning) — why floors are chosen on a development split and scored on held-out data.

## Licence

MIT for code. Synthetic terminology tables are original teaching material under CC0-1.0 (see release.json).
