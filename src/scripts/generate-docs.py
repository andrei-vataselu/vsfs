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


def _command_page_filename(command: str) -> str:
  return f"{_slug(command)}.html"


def _commands_dir() -> Path:
  return DOCS_DIR / "commands"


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
    search_text = html.escape(
        f"{record.domain} {record.command} {record.status} {record.description} {record.notes or ''}"
    )
    parts = [
        (
            f'    <article class="command-card status-{status}" id="cmd-{slug}" '
            f'data-domain="{html.escape(record.domain)}" data-status="{status}" '
            f'data-search="{search_text}">'
        ),
        "      <header class=\"card-header\">",
      (
        '        <a class="command-link" '
        f'href="./commands/{html.escape(_command_page_filename(record.command))}">'
        f'<code class="command-name">vsfs {command}</code></a>'
      ),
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
    count = len(records)
    cards = "\n".join(_command_card(record) for record in records)
    return f"""
      <section class="domain-section" id="domain-{domain_id}" data-domain-section="{domain_id}">
        <header class="domain-header">
          <h2>{label}</h2>
          <span class="domain-count">{count} command{'s' if count != 1 else ''}</span>
        </header>
        <p class="domain-desc">Zensical domain: <strong>{domain_id}</strong></p>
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
    total = 0
    for domain in domains:
        domain_records = by_domain.get(domain.id, [])
        if not domain_records:
            continue
        total += len(domain_records)
        toc_items.append(
            (
                f'<li><a href="#domain-{html.escape(domain.id)}" data-domain-link="{html.escape(domain.id)}">'
                f'{html.escape(domain.label)}</a></li>'
            )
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
  <title>Zensical Command Center</title>
  <link rel="stylesheet" href="./static/docs.css" />
  <script src="./static/docs.js" defer></script>
</head>
<body>
  <header class="site-header" id="top">
    <div class="zen-gradient"></div>
    <div class="container">
      <div class="brand-block">
        <p class="eyebrow">Zensical UI</p>
        <h1>Zensical Command Center</h1>
        <p>CLI intelligence surface for VSFS domains, command states, and rollout signal.</p>
      </div>
      <div class="header-actions">
        <span class="version-pill">{version_label}</span>
        <a class="jump-link" href="#command-canvas">Explore commands</a>
      </div>
    </div>
  </header>

  <main class="container">
    <section class="hero-panel">
      <div>
      <h2>Operational view of the VSFS CLI</h2>
      <p>
        Zensical unifies command discovery, release readiness, and implementation status in one interface.
        Install with <code>pip install vsfs</code>, then run <code>vsfs &lt;command&gt; --help</code> for command options.
      </p>
      <p class="release-note">{release_note}</p>
      </div>
      <dl class="stats-grid" aria-label="Command stats">
        <div><dt>Total commands</dt><dd>{total}</dd></div>
        <div><dt>Domains</dt><dd>{len([d for d in domains if by_domain.get(d.id)])}</dd></div>
        <div><dt>Artifact</dt><dd>CLI catalog</dd></div>
      </dl>
    </section>

    <section class="command-canvas" id="command-canvas">
      <aside class="control-rail" aria-label="Filters">
        <h3>Filters</h3>
        <label class="search-label" for="command-search">Search</label>
        <input id="command-search" type="search" placeholder="search commands, notes, domains" />
        <label class="search-label" for="status-filter">Status</label>
        <select id="status-filter">
          <option value="all">All statuses</option>
          <option value="implemented">Implemented</option>
          <option value="stub">Stub</option>
          <option value="planned">Planned</option>
        </select>
        <h4>Domains</h4>
        <ul class="domain-links">{"".join(toc_items)}</ul>
      </aside>
      <div class="content-grid">
        <div class="content-header">
          <h3>Command registry</h3>
          <span id="visible-count">{total} visible</span>
        </div>
        {"".join(sections)}
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container">
      <p>Zensical UI · VSFS {footer_version} · development docs from <code>main</code> · MIT License</p>
    </div>
  </footer>
</body>
</html>
"""


def build_command_page(record: CommandRecord) -> str:
    status = html.escape(record.status)
    command = html.escape(record.command)
    domain = html.escape(record.domain)
    description = html.escape(record.description)
    footer_version = html.escape(package_version())

    notes_html = ""
    if record.notes:
        notes_html = f'<section class="command-detail"><h2>Notes</h2><p>{html.escape(record.notes)}</p></section>'

    planned_html = ""
    if record.planned_version:
        planned_html = (
            '<section class="command-detail">'
            '<h2>Planned version</h2>'
            f'<p>v{html.escape(record.planned_version)}</p>'
            '</section>'
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Zensical Command: vsfs {command}</title>
  <link rel="stylesheet" href="../static/docs.css" />
</head>
<body>
  <header class="site-header" id="top">
    <div class="zen-gradient"></div>
    <div class="container">
      <div class="brand-block">
        <p class="eyebrow">Zensical UI</p>
        <h1>vsfs {command}</h1>
        <p>Command reference page</p>
      </div>
      <div class="header-actions">
        <span class="version-pill">{html.escape(_version_label())}</span>
        <a class="jump-link" href="../index.html">Back to command directory</a>
      </div>
    </div>
  </header>

  <main class="container command-page-main">
    <section class="hero-panel command-hero">
      <div>
        <h2>Description</h2>
        <p>{description}</p>
      </div>
      <dl class="stats-grid" aria-label="Command metadata">
        <div><dt>Domain</dt><dd>{domain}</dd></div>
        <div><dt>Status</dt><dd>{status}</dd></div>
        <div><dt>CLI</dt><dd><code>vsfs {command}</code></dd></div>
      </dl>
    </section>

    <section class="command-detail">
      <h2>Usage</h2>
      <p>Run <code>vsfs {command} --help</code> for flags and examples.</p>
    </section>
    {planned_html}
    {notes_html}
  </main>

  <footer class="site-footer">
    <div class="container">
      <p>Zensical UI · VSFS {footer_version} · development docs from <code>main</code> · MIT License</p>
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
    commands_dir = _commands_dir()
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    commands_dir.mkdir(parents=True, exist_ok=True)
    ensure_static_assets()
    (DOCS_DIR / "index.html").write_text(
        build_index_html(records, domains),
        encoding="utf-8",
    )
    for record in records:
      (commands_dir / _command_page_filename(record.command)).write_text(
        build_command_page(record),
        encoding="utf-8",
      )
    (DOCS_DIR / "STATUS.md").write_text(build_status_md(records), encoding="utf-8")
    (DOCS_DIR / ".nojekyll").write_text("", encoding="utf-8")
    legacy_zensical = DOCS_DIR / "zensical.yaml"
    if legacy_zensical.exists():
        legacy_zensical.unlink()
    print(f"Wrote CLI docs under {DOCS_DIR} (version {package_version()})")


if __name__ == "__main__":
    main()
