# Contributing to VSFS

Development assets live in the git repository only. They are not shipped in the PyPI wheel.

## Clone and editable install

```bash
git clone <repo-url>
cd vsfs
py -m pip install -e ".[contributor]"
```

## Local development (`src/dev/`)

See [src/dev/README.md](src/dev/README.md) for Docker Neo4j, `src/dev/vsfs.yaml`, and Python tools under `src/scripts/`.

```bash
vsfs setup --dev --non-interactive --force -c src/dev/vsfs.yaml
py src/scripts/dev_up.py
vsfs validate -c src/dev/vsfs.yaml
```

Contributor-only CLI hints:

- `vsfs help --dev` - shows paths into `src/dev/`
- `VSFS_DEV=1` - treats the environment as contributor dev mode for setup success hints (when `src/dev/` is present)

## Command registry and docs

CLI implementation status lives in `src/vsfs/data/command-registry.yaml` (single source of truth). After changing commands or status, push to `main` — the [Docs workflow](.github/workflows/docs.yml) regenerates and publishes the site to [GitHub Pages](https://andrei-vataselu.github.io/Version-Shift-Forecasting-System/).

Generated docs files (`docs/index.html`, `docs/STATUS.md`, `docs/.nojekyll`) are CI-owned artifacts and should not be committed from local development.

## Branching and releases

Never add `Co-authored-by: Cursor` (or any Cursor agent trailer) to commits. CI rejects those trailers on every run.

| Branch | Purpose |
| --- | --- |
| `main` | Development — docs deploy here automatically |
| `release/v*` | Production — e.g. `release/v1.0.0` creates tag `v1.0.0`, GitHub release, and wheel |

**Production release:** push a branch named `release/vMAJOR.MINOR.PATCH` (example for testing: `release/v0.0.1`). CI must pass first; then the [Release workflow](.github/workflows/release.yml) tags the commit and publishes the GitHub release with the wheel.

**Docs:** [GitHub Pages](https://andrei-vataselu.github.io/Version-Shift-Forecasting-System/) rebuild on `main` pushes and show the latest `release/v*` version automatically.

Validate a version locally:

```bash
py src/scripts/validate-release-tag.py v0.0.2
py src/scripts/validate-release-tag.py --from-branch release/v0.0.2
```

## Build release wheel locally

```bash
py src/scripts/build.py
py src/scripts/install_release.py
py .venv-release/Scripts/python -m vsfs.main version   # Windows
# py .venv-release/bin/python -m vsfs.main version   # Linux/macOS
```

## Tests and lint

```bash
pytest
ruff check src tests
```

## Release vs dev packaging

- **Wheel / sdist (PyPI):** `src/vsfs`, root `README.md`, `vsfs.yaml.example`, and packaged data such as `command-registry.yaml`
- **Repo:** `src/dev/`, `src/aws/`, `src/scripts/`, `tests/`, `CONTRIBUTING.md`, and `docs/static/` (UI assets used by CI docs generation), plus optional `[contributor]` extras
