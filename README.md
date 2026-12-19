<img src="docs/assets/codeteam-jj-hero.png" alt="CodeTeam-JJ: an LLM-powered multi-agent framework for repository-level code generation, Jujutsu edition." width="100%">

# CodeTeam-JJ

CodeTeam coordinates Claude Code sessions working on one repository. Each lane owns a part of the code. A coordinator assigns requests, a reviewer checks the proposed changes, and a landing tool tests and publishes them.

This **December 8, 2026 reference checkpoint** uses [Jujutsu](https://jj-vcs.github.io/jj/) for branch flow v5.5. Zones and individual requests use native jj workspaces in a shared repository. The landing tool joins completed requests, tests the proposed squash and publishes it to the Git base branch.

The [example manifest](teams/example.toml) sets `history = "jj"`, the default. The historical `mr` adapter is optional. For the Git worktree edition, see [CodeTeam-CE](https://github.com/codedaptive/codeteam-ce).

## Try the example

Follow the [quickstart](docs/QUICKSTART.md) to build the example agents and preview three lanes against a local Rust workspace. The preview stops before launching sessions or installing services.

| Path | Contents |
| --- | --- |
| [teams/example.toml](teams/example.toml) | A sample team, its lane boundaries and landing settings |
| [catalog](catalog/README.md) and [roles](roles/) | Agent generator, shared skills and session instructions |
| [bin](bin/) | Team setup, landing commands, build queue and tool wrappers |
| [bin/land_v55](bin/land_v55/README.md) | Zone folders, request work, review, landing and publication |
| [v2](v2/README.md) | The herdr runtime, messages and dashboard |
| [zone](zone/docs/TESTING.md) and [share](share/) | Test targets, shared helpers and Claude Code hooks |
| [docs](docs/new-team.md) | Team setup and a [mission template](docs/mission-template.md) |

**Before installing services**, review the [disk watchdog](bin/buildq/watchdog/disk_emergency.py). If enabled, it can delete local Time Machine snapshots and trim caches when free space falls below 20 GB. The preview does not install it.

## Development checks

Run each suite in its own process from the repository root. The suites use different fixture modules.

```sh
bin/py-syntax-check
bin/codeteam-check-manifests
python3 -m pytest -q tests/unit
python3 -m pytest -q catalog/tests
CODETEAM_TEST_GROUP=integration python3 -m pytest -q v2/tests
scripts/check-public.sh
```

To exercise real Git and Jujutsu workspaces on macOS, install jj 0.47.1 at `/opt/homebrew/bin/jj` and run the following from the checkout.

```sh
CODETEAM_TEST_GROUP=integration python3 -m pytest -q tests/integration/test_land_v55_real.py
```

See [zone testing](zone/docs/TESTING.md) for the other test groups.

## License

[MIT](LICENSE)
