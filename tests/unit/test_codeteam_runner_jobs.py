"""share/codeteam_runner_jobs.py alone: the runner jobs whose launchd program is one checkout's
bin/codeteam-land, wherever their manifests live. after_promote with it: tests/unit/land-v52-restart.py.
"""
import plistlib

import pytest

import codeteam_runner_jobs as module


@pytest.mark.parametrize("attribute, expected", [
    ("LABEL_PREFIX", "com.codeteam"),
    ("OLD_LABEL_PREFIX", "com.legacy"),
    ("LABELS", ("com.codeteam.codeteam-land", "com.codeteam.codeteam-recheck", "com.codeteam.codeteam-validate",
                "com.legacy.codeteam-land", "com.legacy.codeteam-recheck", "com.legacy.codeteam-validate")),
])
def test_launchd_label_constants(attribute, expected):
    assert getattr(module, attribute) == expected


def job(agents, label, program, manifest, command):
    agents.mkdir(parents=True, exist_ok=True)
    args = ["/opt/homebrew/opt/python@3.15/bin/python3.15", str(program), str(manifest), command]
    (agents / f"{label}.plist").write_bytes(plistlib.dumps({"Label": label, "ProgramArguments": args}))


def test_a_fork_promote_finds_the_runners_of_its_program_and_not_production_s(tmp_path):
    fork, production, agents = tmp_path / "fork", tmp_path / "production", tmp_path / "LaunchAgents"
    job(agents, "com.legacy.codeteam-land.bricks", fork / "bin/codeteam-land", fork / "teams/bricks.toml", "queue-run")
    job(agents, "com.legacy.codeteam-validate.bricks", fork / "bin/codeteam-land", fork / "teams/bricks.toml",
        "validate-run")
    job(agents, "com.legacy.codeteam-land.codeteam-jj", production / "bin/codeteam-land", fork / "teams/codeteam-jj.toml",
        "queue-run")
    job(agents, "com.legacy.codeteam-recheck.acme", production / "bin/codeteam-land", production / "teams/acme.toml",
        "recheck-run")
    assert module.runner_jobs(fork, agents) == [(fork / "teams/bricks.toml", "queue-run"),
                                                (fork / "teams/bricks.toml", "validate-run")]
    assert module.runner_jobs(production, agents) == [(fork / "teams/codeteam-jj.toml", "queue-run"),
                                                      (production / "teams/acme.toml", "recheck-run")]


def test_the_program_matches_through_a_symlinked_checkout(tmp_path):
    real, agents = tmp_path / "real", tmp_path / "LaunchAgents"
    real.mkdir()
    alias = tmp_path / "alias"
    alias.symlink_to(real, target_is_directory=True)
    job(agents, "com.legacy.codeteam-recheck.a", alias / "bin/codeteam-land", tmp_path / "a.toml", "recheck-run")
    assert module.runner_jobs(real, agents) == [(tmp_path / "a.toml", "recheck-run")]


def test_a_home_manifest_is_read_from_home(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    repo, agents = tmp_path / "repo", tmp_path / "LaunchAgents"
    job(agents, "com.codeteam.codeteam-land.a", repo / "bin/codeteam-land", "~/teams/a.toml", "queue-run")
    assert module.runner_jobs(repo, agents) == [(tmp_path / "teams/a.toml", "queue-run")]

def test_other_jobs_and_unreadable_files_are_not_runners(tmp_path):
    repo, agents = tmp_path / "repo", tmp_path / "LaunchAgents"
    job(agents, "com.legacy.codeteam-buildq", repo / "bin/codeteam-buildq", tmp_path / "x.toml", "run")
    (agents / "com.legacy.codeteam-land.short.plist").write_bytes(
        plistlib.dumps({"ProgramArguments": ["python3", str(repo / "bin/codeteam-land")]}))
    (agents / "com.legacy.codeteam-land.broken.plist").write_text("not a plist")
    assert module.runner_jobs(repo, agents) == []
    assert module.runner_jobs(repo, tmp_path / "none") == []


def test_truncated_runner_plist_is_skipped_beside_good_job(tmp_path):
    repo, agents = tmp_path / "repo", tmp_path / "LaunchAgents"
    job(agents, "com.legacy.codeteam-land.good", repo / "bin/codeteam-land", tmp_path / "a.toml", "queue-run")
    data = (agents / "com.legacy.codeteam-land.good.plist").read_bytes()
    (agents / "com.legacy.codeteam-land.a-truncated.plist").write_bytes(data[:len(data) // 2])
    assert module.runner_jobs(repo, agents) == [(tmp_path / "a.toml", "queue-run")]


@pytest.mark.parametrize("jobs, expected", [
    pytest.param([("com.legacy.codeteam-land.zulu", "repo", "old.toml"),
                  ("com.codeteam.codeteam-land.alpha", "repo", "new.toml")],
                 ["new.toml", "old.toml"], id="both-prefixes-in-file-order"),
    pytest.param([("com.legacy.codeteam-land.bricks", "repo", "old.toml"),
                  ("com.codeteam.codeteam-land.bricks", "repo", "new.toml")], ["new.toml"], id="new-wins"),
    pytest.param([("com.legacy.codeteam-land.bricks", "repo", "old.toml"),
                  ("com.codeteam.codeteam-land.bricks", "other", "new.toml")], ["old.toml"], id="other-checkout"),
    pytest.param([("com.legacy.codeteam-land.bricks", "repo", "old.toml"),
                  ("com.codeteam.codeteam-land.bricks", "broken", "new.toml")], ["old.toml"], id="broken-plist"),
])
def test_runner_jobs_prefix_selection(tmp_path, jobs, expected):
    repo, agents = tmp_path / "repo", tmp_path / "LaunchAgents"
    for label, owner, manifest in jobs:
        if owner == "broken":
            (agents / f"{label}.plist").write_text("not a plist")
        else:
            job(agents, label, tmp_path / owner / "bin/codeteam-land", tmp_path / manifest, "queue-run")
    assert module.runner_jobs(repo, agents) == [(tmp_path / name, "queue-run") for name in expected]
