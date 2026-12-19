import pytest

from codeteam_team_counts import team_counts


@pytest.mark.parametrize("jobs, expected", [
    ([{"team": "team-acme", "state": "running"}, {"team": "team-acme", "state": "queued", "hold": "warm"},
      {"team": "", "worktree": "/x/team-acme/wo", "state": "queued"},
      {"worktree": "/x/team-widgets/wo", "state": "running"}, {"state": "queued"},
      {"worktree": "/x/no-team/wo", "state": "running"}],
     {"acme": {"running": 1, "waiting": 2}, "widgets": {"running": 1, "waiting": 0}, "-": {"running": 1, "waiting": 1}}),
    ([{"team": "team-a", "state": "done"}, {"team": "team-b", "state": "broken"}], {}),
], ids=["running-waiting-fallback", "settled"])
def test_team_counts(jobs, expected):
    assert team_counts(jobs) == expected
