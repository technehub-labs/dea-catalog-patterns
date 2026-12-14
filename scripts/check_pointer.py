#!/usr/bin/env python3
"""Gate 2: metamodel-pointer.yaml is present and internally consistent.

The pointer carries two blocks with two consumers (FOUNDATIONS §5): the
top-level identity keys (consumed by regenerate_catalog.py) and the
`metamodel:` allocation block (validated by validate-against-model.yml
against the pinned root-model ref and asserted here).

A finding here means the pointer drifted from its allocation. Fix the
allocation in dea-architecture-framework, not this file.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent

REQUIRED_IDENTITY_FIELDS = (
    "id", "name", "abbreviation", "version", "status",
    "metamodel_version", "owner", "description",
)
REQUIRED_METAMODEL_FIELDS = (
    "version", "entity_id", "class_alias", "viewer_url",
)

EXPECTED_ID = "dea:catalog-patterns"
EXPECTED_ABBREVIATION = "AP"
EXPECTED_METAMODEL_VERSION = "v0.9.3"
EXPECTED_ENTITY_ID = "dea:entity-architecture-pattern"
EXPECTED_CLASS_ALIAS = "AP"
EXPECTED_LAYER = 'L2'


def main() -> int:
    findings: list[str] = []

    path = REPO / "metamodel-pointer.yaml"
    if not path.exists():
        print("FAIL: metamodel-pointer.yaml is missing")
        print("Findings: 1")
        return 1

    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}

    for field in REQUIRED_IDENTITY_FIELDS:
        if field not in doc:
            findings.append(f"missing identity field: {field}")

    if doc.get("id") != EXPECTED_ID:
        findings.append(f"id is {doc.get('id')!r}, expected {EXPECTED_ID!r}")
    if doc.get("abbreviation") != EXPECTED_ABBREVIATION:
        findings.append(f"abbreviation is {doc.get('abbreviation')!r}, expected {EXPECTED_ABBREVIATION!r}")

    mm = doc.get("metamodel") or {}
    for field in REQUIRED_METAMODEL_FIELDS:
        if field not in mm:
            findings.append(f"missing metamodel field: {field}")

    if mm.get("version") != EXPECTED_METAMODEL_VERSION:
        findings.append(f"metamodel.version is {mm.get('version')!r}, expected {EXPECTED_METAMODEL_VERSION!r}")
    if mm.get("entity_id") != EXPECTED_ENTITY_ID:
        findings.append(f"metamodel.entity_id is {mm.get('entity_id')!r}, expected {EXPECTED_ENTITY_ID!r}")
    if mm.get("class_alias") != EXPECTED_CLASS_ALIAS:
        findings.append(f"metamodel.class_alias is {mm.get('class_alias')!r}, expected {EXPECTED_CLASS_ALIAS!r}")
    if mm.get("layer") != EXPECTED_LAYER:
        findings.append(f"metamodel.layer is {mm.get('layer')!r}, expected {EXPECTED_LAYER!r}")
    # The primary allocation and additional allocations must match the
    # complete two-entity catalogue contract, not merely contain a valid
    # primary entity. The root-model validator independently checks these
    # declarations against the pinned OpenDEAM release.
    expected_allocations = {
        ("dea:entity-architecture-pattern", "AP", "pattern_kind", "L2", "L2-reusable-knowledge"),
        ("dea:entity-technology", "TEC", "technology_kind", "L5", "L5-technology"),
    }
    declared_allocations = [mm, *(doc.get("entities") or [])]
    actual_allocations = {
        (
            item.get("entity_id"),
            item.get("class_alias"),
            item.get("discriminator"),
            item.get("layer"),
            item.get("building_block"),
        )
        for item in declared_allocations
    }
    if actual_allocations != expected_allocations:
        findings.append(
            "allocated entity set does not match the expected Architecture Pattern "
            "and Technology allocations"
        )

    version = str(mm.get("version", ""))
    if not re.fullmatch(r"v\d+\.\d+\.\d+(-[a-z0-9.]+)?", version):
        findings.append(f"metamodel.version {version!r} is not a well-formed pin (vX.Y.Z[-tag])")

    links = doc.get("links") or {}
    for link in ("metamodel_repo", "root_model", "github"):
        if link not in links:
            findings.append(f"missing links.{link}")

    if findings:
        for f in findings:
            print(f"FAIL: {f}")
        print(f"Findings: {len(findings)}")
        return 1

    print("OK: pointer present and internally consistent")
    print("Findings: 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
