# SNOMED CT Logical Model

| Field | Note |
| --- | --- |
| Problem | What components make a SNOMED-like terminology release. |
| Concepts | Concept; description; relationship; reference set; active flag; module; effective time. |
| Definition | The logical model separates identifiers, human terms, defining relationships, and subsets. |
| Example | RF2-shaped tables under `data/synthetic/acs-2026.12.0/`. |
| Evidence | Official SNOMED International documentation. |
| Limitation | We use synthetic content that is RF2-shaped, not a licensed edition. |
| Implementation implication | Importer validates product header and rejects SCTIDs. |
| Question tested in code | Does `test_importer_rejects_snomed_uris_and_sctids` fail closed? |
