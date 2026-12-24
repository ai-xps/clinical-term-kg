# ADR 0007 — Licensed UK SNOMED CT stays local

## Decision

Keep the public Clinical Term KG synthetic. A licensed SNOMED CT UK Clinical Edition may exist on this machine for teaching lookup, outside this repository.

## Named edition

| Field | Value |
| --- | --- |
| Edition | SNOMED CT UK Clinical Edition |
| TRUD item | 101, RF2 Full, Snapshot and Delta |
| Release | `SNOMEDCT2_43.2.0_20261118000001` (`43.2.0`, 25 November 2026; files revised 16 December 2026) |
| Licence holder | The local TRUD account holder who accepted the UKTC UK National Release Affiliate Licence |
| Permitted use | Local synthetic teaching lookup beside the ACS slice. Not clinical care. Not a public redistribution. |
| Storage | `~/Documents/TRUD/snomed-uk-clinical-43.2.0/` |

## Status

Accepted for local teaching storage. The public importer still rejects SNOMED URIs and SCTID-shaped identifiers.

## Consequences

- Public `data/` stays synthetic `CTKG-ACS-*` on `synthetic-acs-2026.12.1`.
- HIP continues to load the synthetic projection only. HIP does not call Snowstorm and does not store SCTIDs.
- EvidenceOps default terminology remains CTKG `POST /normalise`. `EVIDENCEOPS_TERMINOLOGY_MODE=snomed_uk` is opt-in and fail-closed.
- Default Docker images and public GitHub trees do not vendor the RF2 zip, unpacked release, or local ACS map.
- This ADR does not authorise NHS `production2` or clinical validation.
