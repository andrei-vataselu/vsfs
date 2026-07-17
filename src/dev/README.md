# VSFS local development environment

This folder runs a local Neo4j instance and provides a dev `vsfs.yaml` template for day-to-day CLI work without AWS.

## Prerequisites

- Docker Desktop (or Docker Engine with Compose v2)
- Python 3.12+ and [uv](https://docs.astral.sh/uv/); install VSFS from the repo root with `uv sync`, then prefix commands below with `uv run` or activate `.venv`

## Quick start

1. Copy environment defaults (from repo root):

   ```bash
   cp src/dev/.env.example src/dev/.env
   ```

2. Start Neo4j:

   ```bash
   uv run python src/scripts/dev_up.py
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

With an editable install (`uv sync`), each new `vsfs` process already loads the latest code from `src/vsfs/`. For a continuous feedback loop while you edit:

```bash
uv run python src/scripts/dev_watch.py
uv run python src/scripts/dev_watch.py --cmd "pytest -q tests/test_setup.py"
uv run python src/scripts/dev_watch.py --once   # single run, no watch
```

Keep the watcher running in a terminal tab while you work in the editor.

## Repo tooling (Python only)

All contributor scripts live under `src/scripts/`:

| Command                                      | Purpose                         |
| -------------------------------------------- | ------------------------------- |
| `uv build`                                   | Build release wheel + sdist     |
| `uv run vsfs version`                        | Run the packaged CLI            |
| `uv run python src/scripts/generate-docs.py` | Generate Starlight docs content |
| `npm --prefix website run build`             | Build the Astro docs site       |
