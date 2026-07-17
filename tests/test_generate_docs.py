from __future__ import annotations

import importlib.util
from pathlib import Path

from vsfs.core.container import reset_container


def _load_generator():
    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location(
        "generate_docs",
        root / "src" / "scripts" / "generate-docs.py",
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_generate_docs_produces_starlight_content(tmp_path: Path) -> None:
    reset_container()
    module = _load_generator()

    content_dir = tmp_path / "content"
    docs_dir = tmp_path / "docs"
    module.CONTENT_DIR = content_dir
    module.COMMANDS_DIR = content_dir / "commands"
    module.DOMAINS_DIR = content_dir / "domains"
    module.DOCS_DIR = docs_dir
    module.STATUS_MD = docs_dir / "STATUS.md"

    module.main()

    # Landing page: Starlight frontmatter + relative, base-aware links, no legacy branding.
    index_path = content_dir / "index.md"
    assert index_path.is_file()
    index = index_path.read_text(encoding="utf-8")
    assert "VSFS CLI reference" in index
    assert "vsfs setup" in index
    assert "Zensical" not in index
    assert "./commands/setup/" in index
    assert "./domains/setup/" in index
    assert "release/v" in index or "no `release/v*`" in index

    # Per-command page carries a Starlight status badge and usage section.
    setup_cmd = content_dir / "commands" / "setup.md"
    assert setup_cmd.is_file()
    setup_cmd_text = setup_cmd.read_text(encoding="utf-8")
    assert 'title: "vsfs setup"' in setup_cmd_text
    assert "badge:" in setup_cmd_text
    assert "## Usage" in setup_cmd_text
    assert "../domains/setup/" in setup_cmd_text

    # Per-domain page lists its commands.
    setup_domain = content_dir / "domains" / "setup.md"
    assert setup_domain.is_file()
    setup_domain_text = setup_domain.read_text(encoding="utf-8")
    assert "## Commands" in setup_domain_text
    assert "../commands/setup/" in setup_domain_text

    # In-site status page plus the plain-text STATUS.md artifact.
    status_page = content_dir / "status.md"
    assert status_page.is_file()
    assert "Command status" in status_page.read_text(encoding="utf-8")

    status_md = docs_dir / "STATUS.md"
    assert status_md.is_file()
    status_text = status_md.read_text(encoding="utf-8")
    assert "VSFS command status" in status_text
    assert "| Domain | Command | Status |" in status_text
