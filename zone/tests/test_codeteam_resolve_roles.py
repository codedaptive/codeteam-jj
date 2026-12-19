"""Role, name and persona resolution from a manifest."""
import pytest

from codeteam_resolve_roles import resolve_roles


ROLE_ROWS = {
    "no-roles-table": (
        {}, "ccvcslib", ["shared"],
        [
            {"role": "designer", "name": "ccvcslib-dsr", "persona": "skippy"},
            {"role": "orchestrator", "name": "ccvcslib-orc", "persona": "sarc"},
            {"role": "integrator", "name": "ccvcslib-int", "persona": "nagatha"},
            {"role": "guard", "name": "ccvcslib-grd", "persona": "kong"},
            {"role": "publisher", "name": "ccvcslib-pub", "persona": "bilby"},
            {"role": "lane", "name": "ccvcslib-shared", "persona": "simms", "lane": "shared"},
        ],
    ),
    "acme-legacy-table": (
        {"roles": {
            "designer": {"name": "Designer-Acme"},
            "orchestrator": {"name": "Orc-Acme"},
            "integrator": {"name": "Nagatha"},
            "guard": {"name": "Kong"},
            # The publisher row carries acme's Backporter.
            "publisher": {"name": "Backporter"},
            "security": {"abbr": "sec", "persona": "perkins", "name": "Perkins"},
            "lane": {"name": "Coord-{lane}", "persona": "simms"},
        }}, "acme", ["StoreKit"],
        [
            {"role": "designer", "name": "Designer-Acme", "persona": "skippy"},
            {"role": "orchestrator", "name": "Orc-Acme", "persona": "sarc"},
            {"role": "integrator", "name": "Nagatha", "persona": "nagatha"},
            {"role": "guard", "name": "Kong", "persona": "kong"},
            {"role": "publisher", "name": "Backporter", "persona": "bilby"},
            {"role": "security", "name": "Perkins", "persona": "perkins"},
            {"role": "lane", "name": "Coord-StoreKit", "persona": "simms", "lane": "StoreKit"},
        ],
    ),
    "table-omits-default-role": (
        {"roles": {"orchestrator": {"abbr": "orc", "persona": "sarc", "name": "Orc-X"}}}, "x", [],
        [
            {"role": "designer", "name": "x-dsr", "persona": "skippy"},
            {"role": "orchestrator", "name": "Orc-X", "persona": "sarc"},
            {"role": "integrator", "name": "x-int", "persona": "nagatha"},
            {"role": "guard", "name": "x-grd", "persona": "kong"},
            {"role": "publisher", "name": "x-pub", "persona": "bilby"},
        ],
    ),
    "lane-pattern": (
        {"roles": {"lane": {"name": "lead-{lane}-coord"}}}, "x", ["a", "b"],
        [
            {"role": "designer", "name": "x-dsr", "persona": "skippy"},
            {"role": "orchestrator", "name": "x-orc", "persona": "sarc"},
            {"role": "integrator", "name": "x-int", "persona": "nagatha"},
            {"role": "guard", "name": "x-grd", "persona": "kong"},
            {"role": "publisher", "name": "x-pub", "persona": "bilby"},
            {"role": "lane", "name": "lead-a-coord", "persona": "simms", "lane": "a"},
            {"role": "lane", "name": "lead-b-coord", "persona": "simms", "lane": "b"},
        ],
    ),
}


@pytest.mark.parametrize("manifest, team_id, lanes, expected", ROLE_ROWS.values(), ids=ROLE_ROWS)
def test_resolve_roles(manifest, team_id, lanes, expected):
    assert resolve_roles(manifest, team_id, lanes) == expected
