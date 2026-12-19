# Preview an example team

Use macOS with Git, Python 3.12 or newer, and a configured Git author. Run these commands from the root of a fresh CodeTeam-JJ checkout. The sample uses `~/codeteam-work/team-acme-widgets`. Use an empty location so the catalog installer has no existing team settings to update.

## Create a local product

The sample manifest describes a Rust workspace with three packages. These files are sufficient to preview the lane layout. Building a product will also require Cargo and a Makefile with the targets described in [the setup checklist](new-team.md).

```sh
export CODETEAM_HOME="$PWD"
export PATH="$CODETEAM_HOME/bin:$CODETEAM_HOME/v2/bin:$PATH"
team="$HOME/codeteam-work/team-acme-widgets"
repo="$team/design/acme-widgets-main"
(
  set -e
  mkdir -p "$team/design"
  mkdir "$repo"
  cd "$repo"
  git init -b main
  printf '[workspace]\nmembers = ["crates/*"]\n' > Cargo.toml
  for name in widget-core widget-store widget-cli; do
    mkdir -p "crates/$name/src"
    printf '[package]\nname = "%s"\nversion = "0.1.0"\n' "$name" > "crates/$name/Cargo.toml"
    touch "crates/$name/src/lib.rs"
  done
  touch Cargo.lock Makefile
  git add .
  git commit -m "Example workspace"
)
```

## Build the agents and check the layout

```sh
python3 -I catalog/generate.py example --install "$team"
bin/codeteam-check-manifests
bin/codeteam init teams/example.toml --lanes core,store,cli --dry-run
```

The catalog builds agents under `catalog/build/example` and installs them under the example team's `team/claude` directory. The manifest check should report one successful load on a fresh clone. The dry run should list `core`, `store` and `cli`, then exit without creating sessions.

## Configure a real team

Copy [the manifest](../teams/example.toml) and [catalog product](../catalog/products/example/) under a new name. Replace the paths, models, ownership rules and test commands. Check the permission settings before launching agents. Keep local manifests and settings out of version control. If you use CodeGraph, review [mcp.example.json](../mcp.example.json) and copy it to `mcp.json` to enable it.

Running sessions requires Claude Code and herdr. For v5.5 landing, install Jujutsu with `brew install jj` and check that `/opt/homebrew/bin/jj --version` works. This checkpoint targets jj 0.47.1. The example sets `history = "jj"` under `[land]`. Teams using tool checks and receipts also need compatible versions of cctao and ccjin. Read [the landing guide](../bin/land_v55/README.md) and [runtime guide](../v2/README.md) before installing hooks, starting services or publishing changes.
