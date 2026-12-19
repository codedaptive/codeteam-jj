# service_jobs: runs in bin/codeteam-land's namespace, loaded by land_v55/core.

def service_jobs(team: Team) -> list[tuple[str, str, Path, Path]]:
    return [(f"{prefix}.{team.manifest.stem}", subcommand,
             plist_path(team).with_name(f"{prefix}.{team.manifest.stem}.plist"), team.dir / f"{subcommand}.log")
            for prefix, subcommand in (("com.legacy.codeteam-land", "queue-run"),
                                       ("com.legacy.codeteam-recheck", "recheck-run"),
                                       ("com.legacy.codeteam-validate", "validate-run"))]
