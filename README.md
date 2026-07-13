# VSFS — Version Shift Forecasting System

Enterprise CLI for detecting API changes, mapping them to your codebase, and explaining impact with graph storage and Bedrock agents.

## Requirements

- Python 3.12+
- Neo4j (Aura or self-hosted)
- AWS account with Bedrock access (when you enable AWS deploy)

## Documentation

Live CLI reference: [GitHub Pages](https://andrei-vataselu.github.io/Version-Shift-Forecasting-System/).

- `main` — development docs (auto-deploy)
- `release/v*` — production releases (e.g. `release/v1.0.0` → GitHub release `v1.0.0`)

## Quick start

```bash
pip install vsfs
vsfs setup
vsfs validate
vsfs scan --help
vsfs aws deploy --help
```

Copy `vsfs.yaml.example` to `vsfs.yaml` in your project, or pass `-c` / set `VSFS_CONFIG` to your config path.

Run `vsfs help` for a command overview; use `vsfs <command> --help` for flags.

## Build the CLI locally (release artifact)

Simulates a PyPI install (wheel only, not editable):

```bash
py src/scripts/build_and_run.py
```

Or step by step:

```bash
py src/scripts/build.py
py src/scripts/install_release.py
```

## Repository layout

```
src/
  vsfs/          # Python package (shipped in wheel)
  dev/           # contributor Neo4j + local config (repo only)
  aws/           # CloudFormation templates (repo only)
  scripts/       # Python build, docs, and dev tooling (repo only)
tests/
docs/
```

Note: `docs/index.html`, `docs/STATUS.md`, and `docs/.nojekyll` are generated in CI; only `docs/static/` source assets are maintained in the repository.

## License

MIT
