#!/usr/bin/env python3
"""Generate CLI documentation site (HTML + STATUS.md) from packaged YAML config."""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from vsfs.core.container import get_container  # noqa: E402
from vsfs.core.models import CommandRecord, DomainDefinition  # noqa: E402
from vsfs.core.release_branches import latest_release_branch_name, latest_release_branch_tag  # noqa: E402
from vsfs.core.versioning import package_version  # noqa: E402

DOCS_DIR = ROOT / "docs"
STATIC_DIR = DOCS_DIR / "static"
DOCS_CSS = STATIC_DIR / "docs.css"
DOCS_JS = STATIC_DIR / "docs.js"


def _slug(command: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", command.strip().lower()).strip("-")
    return slug or "command"


def _version_label() -> str:
    latest = latest_release_branch_tag()
    if latest:
        return latest
    return f"dev · {package_version()}"


def _release_note() -> str:
    latest_tag = latest_release_branch_tag()
    latest_branch = latest_release_branch_name()
    if latest_tag and latest_branch:
        return (
            f'Latest production release: <code>{latest_branch}</code> ({latest_tag}) · '
            f'Docs built from <code>main</code> development ({package_version()})'
        )
    return (
        f'Development branch <code>main</code> ({package_version()}) — '
        "no <code>release/v*</code> branches yet"
    )


def _command_card(record: CommandRecord) -> str:
    status = html.escape(record.status)
    command = html.escape(record.command)
    description = html.escape(record.description)
    slug = _slug(record.command)
    parts = [
        f'    <article class="command-card status-{status}" id="cmd-{slug}">',
        "      <header>",
        f'        <code class="command-name">vsfs {command}</code>',
        f'        <span class="status-badge">{status}</span>',
        "      </header>",
        f'      <p class="description">{description}</p>',
    ]
    if record.notes:
        parts.append(f'      <p class="notes">{html.escape(record.notes)}</p>')
    if record.planned_version:
        parts.append(f'      <div class="meta">Planned: v{html.escape(record.planned_version)}</div>')
    parts.append(f'      <div class="help-hint">vsfs {command} --help</div>')
    parts.append("    </article>")
    return "\n".join(parts)


def _domain_section(domain: DomainDefinition, records: list[CommandRecord]) -> str:
    domain_id = html.escape(domain.id)
    label = html.escape(domain.label)
    cards = "\n".join(_command_card(record) for record in records)
    return f"""
      <section class="domain-section" id="domain-{domain_id}">
        <h2>{label}</h2>
        <p class="domain-desc">Commands in the <strong>{domain_id}</strong> domain.</p>
        <div class="command-list">
{cards}
        </div>
      </section>
"""


def build_index_html(records: list[CommandRecord], domains: list[DomainDefinition]) -> str:
    by_domain: dict[str, list[CommandRecord]] = {domain.id: [] for domain in domains}
    for record in records:
        by_domain.setdefault(record.domain, []).append(record)

    toc_items = []
    sections = []
    for domain in domains:
        domain_records = by_domain.get(domain.id, [])
        if not domain_records:
            continue
        toc_items.append(
            f'<li><a href="#domain-{html.escape(domain.id)}">{html.escape(domain.label)}</a></li>'
        )
        sections.append(_domain_section(domain, domain_records))

    version_label = html.escape(_version_label())
    release_note = _release_note()
    footer_version = html.escape(package_version())

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="color-scheme" content="light dark" />
  <title>VSFS CLI Reference</title>
  <link rel="stylesheet" href="./static/docs.css" />
  <script src="./static/docs.js" defer></script>
</head>
<body>
  <header class="site-header">
    <div class="container">
      <div class="brand-block">
        <h1>VSFS CLI</h1>
        <p>Version Shift Forecasting System — command-line reference</p>
      </div>
      <div class="header-actions">
        <span class="version-pill">{version_label}</span>
        <button type="button" class="theme-toggle" id="theme-toggle" aria-label="Toggle color theme">Dark mode</button>
      </div>
    </div>
  </header>

  <main class="container">
    <section class="hero">
      <h2>Command reference</h2>
      <p>
        VSFS is a <strong>CLI tool</strong> for detecting API changes, mapping impact across your codebase,
        and working with graph storage and agents. Install with <code>pip install vsfs</code>, then run
        <code>vsfs &lt;command&gt; --help</code> for flags and examples.
      </p>
      <p style="margin-top:0.75rem;color:var(--text-muted);font-size:0.92rem;">{release_note}</p>
    </section>

    <div class="layout">
      <nav class="toc" aria-label="Domains">
        <h3>Domains</h3>
        <ul>{"".join(toc_items)}</ul>
      </nav>
      <div class="content">
        {"".join(sections)}
      </div>
    </div>
  </main>

  <footer class="site-footer">
    <div class="container">
      <p>VSFS {footer_version} · development docs from <code>main</code> · MIT License</p>
    </div>
  </footer>
</body>
</html>
"""


def build_status_md(records: list[CommandRecord]) -> str:
    lines = [
        "# VSFS command status",
        "",
        f"Package version: `{package_version()}`",
        "",
        "| Domain | Command | Status | Planned version | Description |",
        "| --- | --- | --- | --- | --- |",
    ]
    for record in records:
        planned = record.planned_version or ""
        desc = record.description.replace("|", "\\|")
        lines.append(
            f"| {record.domain} | {record.command} | {record.status} | {planned} | {desc} |"
        )
    lines.append("")
    return "\n".join(lines)


def ensure_static_assets() -> None:
    STATIC_DIR.mkdir(parents=True, exist_ok=True)
    for path in (DOCS_CSS, DOCS_JS):
        if not path.is_file():
            raise FileNotFoundError(f"Missing static asset: {path}")


def main() -> None:
    container = get_container()
    records = container.command_catalog.list_commands()
    domains = container.domain_registry.list_domains()
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    ensure_static_assets()
    (DOCS_DIR / "index.html").write_text(
        build_index_html(records, domains),
        encoding="utf-8",
    )
    (DOCS_DIR / "STATUS.md").write_text(build_status_md(records), encoding="utf-8")
    (DOCS_DIR / ".nojekyll").write_text("", encoding="utf-8")
    legacy_openapi = DOCS_DIR / "openapi.yaml"
    if legacy_openapi.exists():
        legacy_openapi.unlink()
    print(f"Wrote CLI docs under {DOCS_DIR} (version {package_version()})")


if __name__ == "__main__":
    main()
