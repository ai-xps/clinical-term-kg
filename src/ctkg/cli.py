from __future__ import annotations

import argparse
import json

from ctkg.entailment import ontology_path
from ctkg.importer import apply_delta, import_snapshot, repo_data_root
from ctkg.projection import default_out_path, schema_path, write_projection


def import_main() -> None:
    parser = argparse.ArgumentParser(description="Import synthetic ACS releases")
    parser.add_argument("--snapshot-only", action="store_true")
    args = parser.parse_args()
    root = repo_data_root()
    snapshot = import_snapshot(root / "acs-2026.12.0")
    if args.snapshot_only:
        release = snapshot
    else:
        release = apply_delta(snapshot, root / "acs-2026.12.1")
    print(
        json.dumps(
            {
                "release_id": release.meta.release_id,
                "concepts": len(release.concepts),
                "active": len(release.active_concepts()),
                "relationships": len(release.relationships),
                "mappings": len(release.mappings),
            },
            indent=2,
        )
    )


def project_main() -> None:
    root = repo_data_root()
    release = apply_delta(import_snapshot(root / "acs-2026.12.0"), root / "acs-2026.12.1")
    out = default_out_path()
    projection = write_projection(
        release,
        out,
        ontology_path=ontology_path(),
        schema_path=schema_path(),
    )
    print(json.dumps({"out": str(out), "concepts": len(projection["concepts"])}, indent=2))
