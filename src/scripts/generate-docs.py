#!/usr/bin/env python3
"""Generate Astro Starlight docs content (Markdown) from packaged YAML config.

This script is the bridge between the Python command registry (the single source
of truth) and the Astro Starlight documentation site under ``website/``. It writes
Markdown content into ``website/src/content/docs`` which ``astro build`` renders
into the static site, and refreshes the plain-text ``docs/STATUS.md`` report.

Pipeline::

    python src/scripts/generate-docs.py
    npm --prefix website run build
"""

from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from vsfs.core.container import get_container  # noqa: E402
from vsfs.core.models import CommandRecord, DomainDefinition  # noqa: E402
from vsfs.helpers.release_branches import (  # noqa: E402
    latest_release_branch_name,
    latest_release_branch_tag,
)
from vsfs.helpers.versioning import package_version  # noqa: E402

WEBSITE_DIR = ROOT / "website"
CONTENT_DIR = WEBSITE_DIR / "src" / "content" / "docs"
COMMANDS_DIR = CONTENT_DIR / "commands"
DOMAINS_DIR = CONTENT_DIR / "domains"
DOCS_DIR = ROOT / "docs"
STATUS_MD = DOCS_DIR / "STATUS.md"

# Starlight sidebar badge variants keyed by command status.
_STATUS_BADGE_VARIANTS = {
    "implemented": "success",
    "stub": "caution",
    "planned": "note",
}


def _slug(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return slug or "item"


def _fm(value: str) -> str:
    """Return a safely double-quoted YAML scalar for frontmatter."""
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def _cell(value: str) -> str:
    """Escape a value for use inside a Markdown table cell."""
    return value.replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ").strip()


def _badge_variant(status: str) -> str:
    return _STATUS_BADGE_VARIANTS.get(status.lower(), "default")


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
            f"Latest production release: `{latest_branch}` ({latest_tag}) · "
            f"docs built from `main` development ({package_version()})."
        )
    return (
        f"Development branch `main` ({package_version()}) — "
        "no `release/v*` branches yet."
    )


def _group_records_by_domain(
    records: list[CommandRecord],
    domains: list[DomainDefinition],
) -> dict[str, list[CommandRecord]]:
    grouped: dict[str, list[CommandRecord]] = {domain.id: [] for domain in domains}
    for record in records:
        grouped.setdefault(record.domain, []).append(record)
    return grouped


def _active_domain_entries(
    domains: list[DomainDefinition],
    by_domain: dict[str, list[CommandRecord]],
) -> list[tuple[DomainDefinition, list[CommandRecord]]]:
    return [
        (domain, domain_records)
        for domain in domains
        if (domain_records := by_domain.get(domain.id, []))
    ]


def _command_row(record: CommandRecord, prefix: str) -> str:
    # Relative directory links resolve client-side against the current page URL,
    # which already includes the site base -- keeping navigation correct under
    # the versioned GitHub Pages subpaths without any build-time rewriting.
    link = f"[vsfs {record.command}]({prefix}commands/{_slug(record.command)}/)"
    return f"| {link} | {_cell(record.status)} | {_cell(record.description)} |"


def build_index(records: list[CommandRecord], domains: list[DomainDefinition]) -> str:
    by_domain = _group_records_by_domain(records, domains)
    domain_entries = _active_domain_entries(domains, by_domain)
    total = sum(len(rows) for _, rows in domain_entries)

    lines = [
        "---",
        f"title: {_fm('VSFS CLI reference')}",
        f"description: {_fm('CLI for schema and API impact intelligence.')}",
        "---",
        "",
        f"**Version:** {_version_label()}",
        "",
        _release_note(),
        "",
        f"**Total commands:** {total} · **Domains:** {len(domain_entries)}",
        "",
        "Install with `pip install vsfs`, then run `vsfs <command> --help` "
        "for command options.",
        "",
    ]
    for domain, domain_records in domain_entries:
        lines.append(f"## {domain.label}")
        lines.append("")
        lines.append(f"`{domain.id}` domain · [domain page](./domains/{_slug(domain.id)}/)")
        lines.append("")
        lines.append("| Command | Status | Description |")
        lines.append("| --- | --- | --- |")
        for record in sorted(domain_records, key=lambda r: r.command):
            lines.append(_command_row(record, "./"))
        lines.append("")
    return "\n".join(lines) + "\n"


def build_command_page(record: CommandRecord, domain_labels: dict[str, str]) -> str:
    domain_label = domain_labels.get(record.domain, record.domain)
    lines = [
        "---",
        f"title: {_fm('vsfs ' + record.command)}",
        f"description: {_fm(record.description)}",
        "sidebar:",
        "  badge:",
        f"    text: {_fm(record.status)}",
        f"    variant: {_badge_variant(record.status)}",
        "---",
        "",
        f"- **Domain:** [{domain_label}](../domains/{_slug(record.domain)}/)",
        f"- **Status:** {record.status}",
        f"- **CLI:** `vsfs {record.command}`",
        "",
        record.description,
        "",
        "## Usage",
        "",
        f"Run `vsfs {record.command} --help` for flags and examples.",
        "",
    ]
    if record.planned_version:
        lines += ["## Planned version", "", f"`v{record.planned_version}`", ""]
    if record.notes:
        lines += ["## Notes", "", record.notes, ""]
    return "\n".join(lines) + "\n"


def build_domain_page(domain: DomainDefinition, records: list[CommandRecord]) -> str:
    count = len(records)
    lines = [
        "---",
        f"title: {_fm(domain.label)}",
        f"description: {_fm('Commands in the ' + domain.label + ' domain.')}",
        "---",
        "",
        f"Domain identifier: `{domain.id}`",
        "",
        f"This domain groups {count} command{'s' if count != 1 else ''}.",
        "",
        "## Commands",
        "",
        "| Command | Status | Description |",
        "| --- | --- | --- |",
    ]
    for record in sorted(records, key=lambda r: r.command):
        lines.append(_command_row(record, "../"))
    lines.append("")
    return "\n".join(lines) + "\n"


def build_status_page(records: list[CommandRecord]) -> str:
    lines = [
        "---",
        f"title: {_fm('Command status')}",
        f"description: {_fm('Implementation status of every VSFS CLI command.')}",
        "---",
        "",
        f"Package version: `{package_version()}`",
        "",
        "| Domain | Command | Status | Planned version | Description |",
        "| --- | --- | --- | --- | --- |",
    ]
    for record in records:
        planned = record.planned_version or ""
        lines.append(
            f"| {_cell(record.domain)} | {_cell(record.command)} | "
            f"{_cell(record.status)} | {_cell(planned)} | {_cell(record.description)} |"
        )
    lines.append("")
    return "\n".join(lines) + "\n"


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


def _reset_content_dirs() -> None:
    CONTENT_DIR.mkdir(parents=True, exist_ok=True)
    for path in (COMMANDS_DIR, DOMAINS_DIR):
        if path.exists():
            shutil.rmtree(path)
        path.mkdir(parents=True, exist_ok=True)


def _write_index(records: list[CommandRecord], domains: list[DomainDefinition]) -> None:
    (CONTENT_DIR / "index.md").write_text(build_index(records, domains), encoding="utf-8")


def _write_status_page(records: list[CommandRecord]) -> None:
    (CONTENT_DIR / "status.md").write_text(build_status_page(records), encoding="utf-8")


def _write_command_pages(
    records: list[CommandRecord],
    domain_labels: dict[str, str],
) -> None:
    for record in records:
        (COMMANDS_DIR / f"{_slug(record.command)}.md").write_text(
            build_command_page(record, domain_labels),
            encoding="utf-8",
        )


def _write_domain_pages(
    domains: list[DomainDefinition],
    by_domain: dict[str, list[CommandRecord]],
) -> None:
    for domain, domain_records in _active_domain_entries(domains, by_domain):
        (DOMAINS_DIR / f"{_slug(domain.id)}.md").write_text(
            build_domain_page(domain, domain_records),
            encoding="utf-8",
        )


def _write_status_md(records: list[CommandRecord]) -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    STATUS_MD.write_text(build_status_md(records), encoding="utf-8")


def main() -> None:
    container = get_container()
    records = container.command_catalog.list_commands()
    domains = container.domain_registry.list_domains()
    by_domain = _group_records_by_domain(records, domains)
    domain_labels = {domain.id: domain.label for domain in domains}

    _reset_content_dirs()
    _write_index(records, domains)
    _write_command_pages(records, domain_labels)
    _write_domain_pages(domains, by_domain)
    _write_status_page(records)
    _write_status_md(records)
    print(
        f"Wrote Starlight docs content under {CONTENT_DIR} "
        f"and {STATUS_MD} (version {package_version()})"
    )


if __name__ == "__main__":
    main()
