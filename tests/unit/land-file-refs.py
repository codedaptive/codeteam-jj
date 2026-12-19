#!/usr/bin/env -S python3 -u
"""The landed-Markdown check reports file names that name no tracked file, except on a line marked
<!-- external -->: another repository's files or a package's own contents, and except a name
already on a line the landing removed, which the landing did not add."""

import importlib
import pytest

setup = importlib.import_module("land-v55-setup")

cl = setup.load_entry("cl_refs")

TRACKED = ["A/Sources/a.swift", "docs/reference/A_SPEC.md"]
NAMES = {"a.swift": ["A/Sources/a.swift"], "A_SPEC.md": ["docs/reference/A_SPEC.md"]}


@pytest.mark.parametrize("added,removed,extension,expected", [
    pytest.param(["See a.swift and A/Sources/gone.swift:12."], None, False, ["A/Sources/gone.swift"], id="missing"),
    pytest.param(["sample-lab at 1a2b3c: lab/loop_handover.py and vectors/vectors.json <!-- external -->"],
                 None, False, [], id="external"),
    pytest.param(["finder_loop.json <!-- External -->", "selector_manifest.json"],
                 None, False, ["selector_manifest.json"], id="external-line-only"),
    pytest.param(["- census: DataKit/rust/tests/palace_init_refusal.rs refuses (5d6e7f8)"],
                 ["- census: DataKit/rust/tests/palace_init_refusal.rs refuses (1a2b3c4)"],
                 False, [], id="already-present"),
    pytest.param(["See a.swift and gone.rs."], ["See a.swift."], False, ["gone.rs"], id="new-on-edit"),
    pytest.param(["The seam is in `CommunityResidentMain+ManagerLane.swift` and D/CommunityResidentMain+ManagerLane.swift:40."],
                 None, True, [], id="tracked-extension"),
    pytest.param(["See EstateAdmin+NewDatabase.swift."], None, True, ["EstateAdmin+NewDatabase.swift"], id="missing-extension"),
])
def test_missing_file_refs(added, removed, extension, expected):
    tracked = TRACKED + (["apps/d/Sources/D/CommunityResidentMain+ManagerLane.swift"] if extension else [])
    names = {**NAMES, "CommunityResidentMain+ManagerLane.swift": tracked[-1:]} if extension else NAMES
    args = (added, tracked, names) if removed is None else (added, tracked, names, removed)
    assert cl.missing_file_refs(*args) == expected


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
