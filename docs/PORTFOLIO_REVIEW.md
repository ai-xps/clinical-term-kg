# 10-minute portfolio review

Synthetic ACS terminology only. Not clinically validated. Not for patient care.

1. Read [SYSTEM.md](SYSTEM.md) and note that HIP loads a projection; neither package imports the other.
2. Run `make demo`. Confirm tests pass and `POST /normalise` can match a synthetic surface.
3. Run `pytest -q tests/test_normaliser.py` and confirm abstention for unparsed qualifiers, near-tie candidates, release mismatch, and missing relationship provenance.
4. Open [adr/0006-ambiguity-margin-and-abstain.md](adr/0006-ambiguity-margin-and-abstain.md). The closed abstain enum is the contract EvidenceOps already maps.
5. Open [adr/0007-licensed-uk-snomed-local-storage.md](adr/0007-licensed-uk-snomed-local-storage.md). Licensed UK SNOMED CT stays off this public tree.
6. Read [COMPETENCY_QUESTIONS.md](COMPETENCY_QUESTIONS.md) CQ07 and CQ10 for provenance and abstention.

## What a reviewer should not conclude

- That this graph is SNOMED CT or a clinical terminology service.
- That a matched coding is a diagnosis.
- That HIP retrieval scores changed because terminology sits beside the text path.
