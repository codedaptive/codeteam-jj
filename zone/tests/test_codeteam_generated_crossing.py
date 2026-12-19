"""Tests for generated_crossing (which paths outside the walls may cross)."""
import pytest

from codeteam_generated_crossing import generated_crossing
from codeteam_generated_key import generated_key
from lane_walls import Walls


MANIFEST = '''[land.generated]
"acme/*/EmbeddedArtifactsV2.swift" = ["tooling/hooks"]
'''

CROSSING_ROWS = {
    "allowed": (
        MANIFEST, ["tooling/hooks/a.sh", "acme/Sources/EmbeddedArtifactsV2.swift"],
        (["acme/Sources/EmbeddedArtifactsV2.swift"], []),
    ),
    "input-not-changed": (
        MANIFEST, ["tooling/README.md", "acme/Sources/EmbeddedArtifactsV2.swift"],
        ([], ["acme/Sources/EmbeddedArtifactsV2.swift"]),
    ),
    "glob-not-listed": (
        MANIFEST, ["tooling/hooks/a.sh", "acme/Sources/Other.swift"],
        ([], ["acme/Sources/Other.swift"]),
    ),
    "inside-walls-in-neither-list": (
        MANIFEST + '"tooling/output/*" = ["tooling/hooks"]\n',
        ["tooling/hooks/a.sh", "acme/Z/EmbeddedArtifactsV2.swift", "acme/Z/Other.swift",
         "tooling/output/result", "acme/A/EmbeddedArtifactsV2.swift", "acme/A/Other.swift"],
        (["acme/Z/EmbeddedArtifactsV2.swift", "acme/A/EmbeddedArtifactsV2.swift"],
         ["acme/Z/Other.swift", "acme/A/Other.swift"]),
    ),
    "input-outside-walls": (
        '[land.generated]\n"acme/Gen.swift" = ["acme/hooks"]\n',
        ["acme/hooks/x.sh", "acme/Gen.swift"],
        (["acme/Gen.swift"], ["acme/hooks/x.sh"]),
    ),
    "bare-generated-name-any-folder": (
        '[land.generated]\n"EmbeddedArtifactsV2.swift" = ["tooling/hooks"]\n',
        ["tooling/hooks/a.sh", "acme/Sources/EmbeddedArtifactsV2.swift"],
        (["acme/Sources/EmbeddedArtifactsV2.swift"], []),
    ),
    "bare-input-name-any-folder": (
        '[land.generated]\n"acme/Gen.swift" = ["digest.json"]\n',
        ["tooling/x/digest.json", "acme/Gen.swift"],
        (["acme/Gen.swift"], []),
    ),
    "slash-glob-stays-full-path": (
        '[land.generated]\n"Sources/EmbeddedArtifactsV2.swift" = ["tooling/hooks"]\n',
        ["tooling/hooks/a.sh", "acme/Sources/EmbeddedArtifactsV2.swift"],
        ([], ["acme/Sources/EmbeddedArtifactsV2.swift"]),
    ),
}


@pytest.mark.parametrize("manifest, changed, expected", CROSSING_ROWS.values(), ids=CROSSING_ROWS)
def test_generated_crossing(tmp_path, manifest, changed, expected):
    path = tmp_path / "team.toml"
    path.write_text(manifest)
    walls = Walls(lane="tooling", zone="tooling", owns=(),
                  lanes={"tooling": {"path": "tooling"}, "acme": {"path": "acme"}}, zone_docs={})
    assert generated_crossing(changed, walls, generated_key(path)) == expected

