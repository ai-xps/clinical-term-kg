# Glossary

Formal definitions used in this repository. Everyday words appear first; technical names follow.

| Term | Definition |
| --- | --- |
| Terminology | Controlled names and stable identifiers for clinical concepts. |
| Taxonomy | Broader/narrower hierarchy without logical axioms. |
| Ontology | Formal model of classes, properties, and axioms that support entailment. |
| Knowledge graph | Graph of entities and relations with provenance; may use an ontology but need not. |
| Property graph | Labels, relationship types, and properties stored for operational traversal (e.g. Cypher). |
| Stated graph | Relationships and axioms as authored in a release. Current lookup reads this graph. |
| Inferred graph | Relationships derived by a checker or reasoner. Derived artefact; not written back into the stated snapshot. |
| Primitive | Concept whose meaning is not fully defined by necessary and sufficient conditions. Chest pain is primitive here. |
| Sufficiently defined | Concept whose defining relationships are necessary and sufficient. STEMI is sufficiently defined here. |
| Reference set | Named set of members (descriptions, concepts, or associations) with attributes such as acceptability. |
| Language reference set | Maps descriptions to acceptability: preferred, acceptable, or unacceptable. |
| Association reference set | Links inactive concepts to targets (e.g. REPLACED_BY). |
| Post-coordination | Combining a focus concept with qualifier relationships (e.g. chest pain + left + severe) rather than minting a new pre-coordinated code. |
| Pre-coordination | A single concept that already encodes a combination. |
| Relationship group | Bundle of attribute relationships that must be interpreted together for one expression. |
| Provenance | Passage id, release id, and validation status that justify an edge. Unsupported edges are rejected. |
| Projection | Versioned JSON export validated against a schema before the platform loads it. |
| Mapping | Link from a local pathway code to a terminology concept, with review state and reviewer_confidence. |
| reviewer_confidence | Reviewer's recorded belief in [0, 1] for ordering candidates. Not a calibrated probability. Not read by the Bayesian network. |
| Normalisation | Mapping a surface string to a concept coding plus qualifiers, or a named abstain reason. |
| Open world | OWL does not treat missing information as false. Absence of laterality does not entail that laterality is absent. |
| Closed shapes | SHACL requires fields to be present. Missing laterality on a post-coordinated chest-pain shape fails validation. |
