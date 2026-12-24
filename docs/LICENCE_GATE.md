# Licence gate

This repository ships synthetic teaching terminology only.

## Current release header (required)

| Field | Required value |
| --- | --- |
| `product` | `synthetic-clinical-term-kg` |
| `licence` | `CC0-1.0` |
| `module_id` | `ctkg-module-acs` |

The importer rejects any release whose header does not match these values.

## Door for a licensed edition

A real SNOMED CT (or other licensed) edition may enter only after an Architecture Decision Record that names:

1. Edition and release date.
2. Licence holder.
3. Permitted use for this teaching repository.
4. Storage location outside the Healthcare Intelligence Platform corpus path.
5. Explicit statement that the platform still does not vendor licensed content into its default Docker image.

Until that ADR exists, no SCTID, no `http://snomed.info/sct` URI, and no SNOMED description text may appear in `data/`.

ADR 0007 records that a licensed UK Clinical Edition may be stored locally outside this repository. The public importer and `data/` remain synthetic.

## Related

- [IDENTIFIER_POLICY.md](IDENTIFIER_POLICY.md)
- [adr/0001-synthetic-until-licence.md](adr/0001-synthetic-until-licence.md)
- [healthcare-intel-platform GROWTH.md](https://github.com/ai-xps/healthcare-intel-platform/blob/main/docs/GROWTH.md) forbids SNOMED content before a licence check.
