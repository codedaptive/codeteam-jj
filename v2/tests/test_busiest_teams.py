"""busiest_teams (work order teamslot, decision 7): the deck's order of teams by build queue counts. Unit tests:
the pure function only."""
import unittest

from codeteam2.deck.busiest_teams import busiest_teams


class BusiestTeamsTests(unittest.TestCase):
    def test_teams_by_running_then_waiting_then_name(self):
        cases = (("more running first", {"widgets": {"running": 1, "waiting": 0}, "acme": {"running": 8, "waiting": 3},
                                         "samplelab": {"running": 0, "waiting": 9}},
                  [("acme", 8, 3), ("widgets", 1, 0), ("samplelab", 0, 9)]),
                 ("a running tie puts more waiting first", {"a": {"running": 2, "waiting": 1},
                                                            "b": {"running": 2, "waiting": 4}},
                  [("b", 2, 4), ("a", 2, 1)]),
                 ("a full tie in name order", {"zeta": {"running": 1, "waiting": 2},
                                               "widgets": {"running": 1, "waiting": 0},
                                               "acme": {"running": 8, "waiting": 3},
                                               "alpha": {"running": 1, "waiting": 2}, "-": {"running": 1, "waiting": 2}},
                  [("acme", 8, 3), ("-", 1, 2), ("alpha", 1, 2), ("zeta", 1, 2), ("widgets", 1, 0)]),
                 ("no teams", {}, []),
                 ("a count that is not a number is zero", {"a": {"running": True, "waiting": "3"}, "b": {"waiting": 1},
                                                           "c": 5, "d": {"running": float("nan"), "waiting": None}},
                  [("b", 0, 1), ("a", 0, 0), ("c", 0, 0), ("d", 0, 0)]))
        for name, teams, order in cases:
            with self.subTest(name):
                self.assertEqual(busiest_teams(teams), order)
