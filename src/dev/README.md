# VSFS local development environment

This folder runs a local Neo4j instance and provides a dev `vsfs.yaml` template for day-to-day CLI work without AWS.

## Prerequisites

- Docker Desktop (or Docker Engine with Compose v2)
- Python 3.12+ with VSFS installed from the repo root: `py -m pip install -e ".[dev]"`

## Quick start

1. Copy environment defaults (from repo root):

   ```bash
   cp src/dev/.env.example src/dev/.env
   ```

2. Start Neo4j:

   ```bash
   py src/scripts/dev_up.py
   ```

3. Export `NEO4J_PASSWORD` (default `vsfsdev` from `.env.example`) or load `src/dev/.env`.

4. Generate or refresh dev config:

   ```bash
   vsfs setup --dev --non-interactive --force -c src/dev/vsfs.yaml
   ```

5. Point the CLI at the dev config and validate:

   ```bash
   export VSFS_CONFIG=src/dev/vsfs.yaml   # Linux/macOS
   # $env:VSFS_CONFIG = "src/dev/vsfs.yaml"   # Windows PowerShell
   vsfs validate
   vsfs help
   ```

## Neo4j

- Browser UI: http://localhost:7474
- Bolt: `bolt://localhost:7687`
- User `neo4j`, password from `NEO4J_PASSWORD` (see `src/dev/.env.example`)

Data persists in the Docker volume `vsfs-neo4j-data`.

## Configuration

- `src/dev/vsfs.yaml` — tenant `dev-local`, local Neo4j, AWS deploy disabled
- Use `-c src/dev/vsfs.yaml` or `VSFS_CONFIG=./src/dev/vsfs.yaml`

For an interactive wizard (tenant, repos, optional AWS):

```bash
vsfs setup --dev
```

See `vsfs setup --help`.

## Hot reload (on save)

With an editable install (`py -m pip install -e ".[dev]"`), each new `vsfs` process already loads the latest code from `src/vsfs/`. For a continuous feedback loop while you edit:

```bash
py src/scripts/dev_watch.py
py src/scripts/dev_watch.py --cmd "pytest -q tests/test_setup.py"
py src/scripts/dev_watch.py --once   # single run, no watch
```

Keep the watcher running in a terminal tab while you work in the editor.

## Repo tooling (Python only)

All contributor scripts live under `src/scripts/`:

| Command | Purpose |
| --- | --- |
| `py src/scripts/build.py` | Build release wheel |
| `py src/scripts/install_release.py` | Install wheel into `.venv-release` |
| `py src/scripts/build_and_run.py` | Install + run `vsfs version` |
| `py src/scripts/generate-docs.py` | Regenerate GitHub Pages docs |
| `py src/scripts/tag_release.py` | Suggest next release tag |
