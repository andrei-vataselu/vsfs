from __future__ import annotations

import importlib.util
from pathlib import Path
import re

from vsfs.core.container import reset_container


def test_generate_docs_produces_cli_site(tmp_path: Path) -> None:
    reset_container()
    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location(
        "generate_docs",
        root / "src" / "scripts" / "generate-docs.py",
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.DOCS_DIR = tmp_path
    module.STATIC_DIR = root / "docs" / "static"
    module.DOCS_CSS = module.STATIC_DIR / "docs.css"
    module.DOCS_JS = module.STATIC_DIR / "docs.js"
    module.main()

    index_path = tmp_path / "index.html"
    assert index_path.is_file()
    html = index_path.read_text(encoding="utf-8")
    assert "Zensical Command Center" in html
    assert "Zensical UI" in html
    assert "vsfs setup" in html
    assert "swagger" not in html.lower()
    assert "id=\"command-search\"" in html
    assert "id=\"status-filter\"" in html
    assert "release/v" in html or "no <code>release/v*</code>" in html
    assert (tmp_path / "STATUS.md").is_file()
    assert (tmp_path / "commands").is_dir()
    assert (tmp_path / "commands" / "setup.html").is_file()

    setup_html = (tmp_path / "commands" / "setup.html").read_text(encoding="utf-8")
    assert "vsfs setup" in setup_html
    assert "Description" in setup_html

    command_links = re.findall(r"href=\"\./commands/[^\"]+\"", html)
    assert command_links
    assert not (tmp_path / "zensical.yaml").exists()
