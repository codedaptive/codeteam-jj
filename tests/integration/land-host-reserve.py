#!/usr/bin/env -S python3 -u
"""Stage 6 and reservation commands joined to the real file-backed HostReservation store.

Fixed UTC time, isolated home and unchanged external seams keep all four original sequences real.
"""

import sys

import pytest


REMOTE = {"host": "validationHost", "path": "~/codeteam-work/landing/x", "suite": "make test"}


def test_reserved_host_starts_no_run_and_says_why_once(host_reserving):
    case, said = host_reserving, set()
    case.store.take("validationHost", 30, "samplelab", "S-208 timed run", case.now)
    result, out = case.due(REMOTE, said)
    assert result is None
    assert all(token in out for token in ("Stage 6", "c0ffee1234", "validationHost", "samplelab", "12:30", "S-208"))
    assert case.due(REMOTE, said) == (None, "")


def test_expired_reservation_holds_nothing(host_reserving):
    case = host_reserving
    case.store.take("validationHost", 1, "samplelab", "timed", case.now - 120)
    assert case.due(REMOTE, set()) == ((REMOTE, "c0ffee1234567890"), "")


def test_host_reserve_then_release_by_the_same_team(host_reserving):
    case = host_reserving
    code, out, err = case.run_cmd(case.cl.cmd_host_reserve, "samplelab", host="validationHost", minutes=20.0, reason="S-208")
    assert (code, err) == (0, "")
    assert all(token in out for token in ("validationHost", "samplelab", "12:20"))
    assert case.store.held("validationHost", case.now) == {
        "host": "validationHost",
        "by": "samplelab",
        "reason": "S-208",
        "since": 1794744000.0,
        "until": 1794745200.0,
    }
    code, out, err = case.run_cmd(case.cl.cmd_host_release, "samplelab", host="validationHost")
    assert (code, err) == (0, "")
    assert "validationHost" in out
    assert case.store.held("validationHost", case.now) is None


def test_host_reserve_over_the_cap_and_release_by_another_team_are_refused(host_reserving):
    case = host_reserving
    code, out, err = case.run_cmd(case.cl.cmd_host_reserve, "samplelab", host="validationHost", minutes=600.0, reason="long")
    assert (code, out) == (5, "")
    assert all(token in err for token in ("host-reserve:", "0", "90", "600"))
    assert case.store.held("validationHost", case.now) is None
    case.run_cmd(case.cl.cmd_host_reserve, "samplelab", host="validationHost", minutes=20.0, reason="S-208")
    code, out, err = case.run_cmd(case.cl.cmd_host_release, "acme", host="validationHost")
    assert (code, out) == (5, "")
    assert all(token in err for token in ("host-release:", "validationHost", "acme"))
    assert case.store.held("validationHost", case.now)["by"] == "samplelab"


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q", *sys.argv[1:]]))
