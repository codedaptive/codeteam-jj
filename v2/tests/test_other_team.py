"""Unit coverage for routing messages to another team's manifest."""
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from codeteam2 import cli  # noqa: E402


@pytest.fixture
def teams(tmp_path):
    for name in ("widgets", "codeteam", "codeteam-jj", "acme"):
        (tmp_path / f"{name}.toml").write_text(f'product = "{name}"\n')
    (tmp_path / "ccjin.toml").write_text('product = "jin"\n')
    # A malformed sibling must not stop the manifest scan.
    (tmp_path / "aaa.toml").write_bytes(b"\xff\xfe")
    return {
        "widgets": SimpleNamespace(product="widgets", manifest=str(tmp_path / "widgets.toml")),
        "codeteam": SimpleNamespace(product="codeteam", manifest=str(tmp_path / "codeteam.toml")),
        "codeteam-jj": SimpleNamespace(product="codeteam-jj", manifest=str(tmp_path / "codeteam-jj.toml")),
    }


@pytest.mark.parametrize("source, recipient, kind, expected", [
    pytest.param("widgets", "codeteam", "REQUEST", "codeteam.toml", id="request-codeteam"),
    pytest.param("widgets", "Orc-Codeteam", "NOTE", "codeteam.toml", id="note-codeteam-orc"),
    pytest.param("widgets", "codeteam", "ANSWER", None, id="answer-codeteam"),
    pytest.param("widgets", "Orc-Acme", "ANSWER", "acme.toml", id="answer-acme-orc"),
    pytest.param("widgets", "Acme-Orc", "NOTE", "acme.toml", id="note-acme-suffix-orc"),
    pytest.param("widgets", "Widgets-Orc", "NOTE", None, id="own-suffix-orc"),
    pytest.param("widgets", "Nobody-Orc", "NOTE", None, id="missing-suffix-team"),
    pytest.param("widgets", "Orc-Widgets", "NOTE", None, id="own-orc"),
    pytest.param("widgets", "Orc-Nobody", "NOTE", None, id="missing-team"),
    pytest.param("codeteam", "Orc-Widgets", "ANSWER", "widgets.toml", id="answer-widgets-orc"),
    pytest.param("codeteam-jj", "Orc-Jin", "ANSWER", "ccjin.toml", id="answer-jin-orc"),
    pytest.param("codeteam-jj", "Orc-Codeteam-jj", "ANSWER", None, id="own-codeteam-jj-orc"),
])
def test_other_team(teams, tmp_path, source, recipient, kind, expected):
    actual = cli.other_team(teams[source], recipient, kind)
    if expected is None:
        assert actual is None
    else:
        assert actual == tmp_path / expected
