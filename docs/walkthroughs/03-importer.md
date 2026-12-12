# Walkthrough — importer

The snapshot loads RF2-shaped tables under a fixed product header. The delta inactivates the duplicate ACS concept and records REPLACED_BY. Current lookup hides the inactive concept; history still finds it. Only accepted mappings participate in normalisation. Negation, severity, and laterality stay as qualifiers on the focus concept. Every normalisation appends an audit record keyed by surface hash.
