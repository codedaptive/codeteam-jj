# tell_owner: runs in bin/codeteam-land's namespace, loaded by land_v55/core.

def tell_owner(team, title, body):
    """A herdr notice for Owner ([land].owner_notify overrides: a command with {title} and {body})."""
    tmpl = team.c("owner_notify", None)
    if tmpl:
        spawn(tmpl.format(title=shlex.quote(title), body=shlex.quote(body)))
        return
    env = dict(os.environ, HERDR_SESSION=team.m.get("v2", {}).get("herdr_session", "codeteam"))
    spawn(" ".join(shlex.quote(x) for x in ["herdr", "notification", "show", title, "--body", body, "--sound", "request"]),
          env=env)
