from pathlib import Path

from buildq.watchdog.constants import WORKSPACE, TEAMS


def manifests(teams=None, workspace=None):
    """Every team's manifest, one per team (production's teams/*.toml stems and every workspace/team-<x> folder): the
    first found of its placed copy team-<x>/team/manifest/<x>.toml, production's teams/<x>.toml, and its clone's
    first sorted team-<x>/design/*/teams/<x>.toml."""
    teams, workspace = Path(teams or TEAMS), Path(workspace or WORKSPACE)
    names = {m.stem for m in teams.glob("*.toml")} | {f.name.removeprefix("team-") for f in workspace.glob("team-*")}
    found = []
    for name in sorted(names):
        folder = workspace / f"team-{name}"
        candidates = [folder / "team" / "manifest" / f"{name}.toml", teams / f"{name}.toml",
                      *sorted(folder.glob(f"design/*/teams/{name}.toml"))]
        found += [m for m in candidates if m.is_file()][:1]
    return found
