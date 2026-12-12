# Competency questions

Twelve cards. Each negative case is part of the requirement.

---

## CQ01 lookup

| Field | Value |
| --- | --- |
| Question | What is the preferred term and the acceptable synonyms for STEMI in release `2026.12.0`? |
| Competency | Description lookup with language reference-set acceptability |
| Answer type | Preferred string + list of acceptable synonyms |
| Negative case | An unacceptable synonym is absent from the preferred display |
| Query sketch | Descriptions for concept + language refset acceptability filters |
| Acceptance | Preferred term returned; unacceptable synonym excluded |

## CQ02 release status

| Field | Value |
| --- | --- |
| Question | Which concepts are active in `2026.12.0` and inactive in `2026.12.1`? |
| Competency | Release lifecycle / active flag |
| Answer type | Concept id list |
| Negative case | Current lookup for `2026.12.1` still returns the inactivated concept |
| Query sketch | Diff active flags across releases; current lookup filter |
| Acceptance | Inactive concept hidden from current lookup; present in history |

## CQ03 subsumption

| Field | Value |
| --- | --- |
| Question | What are the descendants of acute coronary syndrome? |
| Competency | IS_A hierarchy |
| Answer type | Concept id set |
| Negative case | Chest pain (a finding) appears in that descendant set |
| Query sketch | Transitive IS_A from ACS |
| Acceptance | STEMI, NSTEMI, unstable angina included; chest pain excluded |

## CQ04 stated versus inferred

| Field | Value |
| --- | --- |
| Question | Which relationship for STEMI exists only in the inferred graph? |
| Competency | Stated vs inferred separation |
| Answer type | Relationship id / type+destination |
| Negative case | Writing the inferred edge back into the stated snapshot |
| Query sketch | Set difference inferred − stated |
| Acceptance | Inferred-only edge reported; stated snapshot unchanged |

## CQ05 negation

| Field | Value |
| --- | --- |
| Question | How is “No chest pain” normalised? |
| Competency | Qualifier preservation (negation) |
| Answer type | Concept + qualifier `{kind: negation, value: absent}` |
| Negative case | A distinct “absence of chest pain” disorder concept |
| Query sketch | `POST /normalise` with surface |
| Acceptance | Focus concept is chest pain; negation qualifier present |

## CQ06 mapping

| Field | Value |
| --- | --- |
| Question | Which pathway code resolves to a concept? |
| Competency | Mapping review state machine |
| Answer type | Concept coding or abstain |
| Negative case | An `in_review` mapping changes the selected concept |
| Query sketch | Filter mappings where state = accepted |
| Acceptance | Only `accepted` mappings participate in normalisation |

## CQ07 provenance

| Field | Value |
| --- | --- |
| Question | Which passage supports the relationship step returned for a terminology path? |
| Competency | Provenance completeness |
| Answer type | Passage id |
| Negative case | An edge with empty passage id is returned |
| Query sketch | Projection edges require `source_passage_id` |
| Acceptance | Every returned step cites an existing platform passage id |

## CQ08 history

| Field | Value |
| --- | --- |
| Question | Which release inactivated the duplicate concept, and what is its REPLACED_BY target? |
| Competency | Historical association |
| Answer type | Release id + target concept id |
| Negative case | The retired id is reused for a new concept |
| Query sketch | Association refset + delta effective time |
| Acceptance | Target named; retired code never reused |

## CQ09 post-coordination

| Field | Value |
| --- | --- |
| Question | How is “severe left-sided chest pain” represented? |
| Competency | Relationship groups / post-coordination |
| Answer type | Expression with one relationship group holding severity and laterality |
| Negative case | Severity attached to a different finding because the group was dropped |
| Query sketch | SHACL post-coordinated shape; group id check |
| Acceptance | Severity and laterality share one group on chest pain |

## CQ10 abstention

| Field | Value |
| --- | --- |
| Question | What happens when provenance is missing or a qualifier cannot be parsed? |
| Competency | Named abstain reasons |
| Answer type | Abstain enum value |
| Negative case | A bare concept returned as if the qualifier had been kept |
| Query sketch | `POST /normalise` on fixtures |
| Acceptance | Returns `provenance_missing` or `qualifier_unparsed`; no silent bare concept |

## CQ11 comparison

| Field | Value |
| --- | --- |
| Question | On a labelled negation item, does the terminology path keep negation where lexical drops it? |
| Competency | Ablation honesty |
| Answer type | Side-by-side retrieval comparison |
| Negative case | Fusion edited to force a terminology win |
| Query sketch | `run_terminology_compare.py` on frozen labels |
| Acceptance | Negation preserved on terminology path; quote still from text path; fusion unchanged |

## CQ12 consistency

| Field | Value |
| --- | --- |
| Question | Does the checker classify defined STEMI under ACS and reject a Finding∩Disorder node? |
| Competency | Entailment and inconsistency |
| Answer type | Classification result + inconsistency flag |
| Negative case | The inconsistent fixture is shipped as the release |
| Query sketch | Entailment checker on stated axioms + mutant fixture |
| Acceptance | STEMI ⊑ ACS; disjointness mutant fails; release graph conforms |
