# Portfolio walkthrough

This strand is the terminology authority for Segment 1 of the Healthcare Intelligence Platform. It does not replace the text-RAG baseline. It answers competency questions about concepts, descriptions, relationships, qualifiers, mappings, release lifecycle, and provenance.

Start with `docs/SCOPE.md` and the twelve cards. Show the Turtle ontology: chest pain is primitive; STEMI is sufficiently defined; Finding is disjoint from Disorder. Show the open-world test: missing laterality fails SHACL and does not become an OWL fact. Import the snapshot and the delta that inactivates the duplicate. Normalise “No chest pain” and show the audit hash. Load the projection in the platform and keep the soap-and-water claim path green. Open `terminology_vs_text.md` and read the losses out loud.

Non-claims: not clinically validated, not SNOMED CT, not a probability model, not allowed to change fusion without a new ADR.
