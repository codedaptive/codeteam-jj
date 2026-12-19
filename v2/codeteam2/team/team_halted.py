"""Team.halted, bound in the class body in team/team.py."""


def halted(self):
    """The user's whole-team stop (v1's team/HALTED): on v2 the loop starts and types nothing,
    and `up` and `launch` start no session, while it exists."""
    return (self.t.home / "HALTED").exists()
