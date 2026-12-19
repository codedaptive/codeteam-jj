import pytest

from codeteam_job_team import job_team


@pytest.mark.parametrize("job,expected", [
    pytest.param({"team": "team-acme", "worktree": "/x/team-widgets/a"}, "team-acme", id="explicit"),
    *[pytest.param({"team": team, "worktree": "/x/team-widgets/team-acme/a"}, "team-widgets", id=f"fallback-{team!r}")
      for team in ("", 42)],
    pytest.param({"worktree": "/x/team-acme/wo"}, "team-acme", id="missing-team"),
    pytest.param({}, None, id="empty"),
    pytest.param({"worktree": "/x/not-team-acme/wo"}, None, id="no-matching-team"),
])
def test_job_team(job, expected):
    assert job_team(job) == expected
