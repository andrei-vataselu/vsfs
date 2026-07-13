from pathlib import Path

import pytest
import yaml

from vsfs.configuration.reader import load_config
from vsfs.configuration.schema import VsfsConfig

EXAMPLE_PATH = Path(__file__).resolve().parents[1] / "vsfs.yaml.example"


def test_load_example_yaml() -> None:
    cfg = load_config(EXAMPLE_PATH)
    assert isinstance(cfg, VsfsConfig)
    assert cfg.tenant.id == "acme-corp"
    assert cfg.storage.neo4j.uri.startswith("bolt://")
    assert len(cfg.repos) == 2
    assert cfg.repos[0].scanners == ["python", "zensical"]
    assert cfg.aws.deploy.stack_name == "vsfs-acme-dev"


def test_example_yaml_roundtrip_schema() -> None:
    raw = yaml.safe_load(EXAMPLE_PATH.read_text(encoding="utf-8"))
    cfg = VsfsConfig.model_validate(raw)
    assert cfg.monitors.watch is not None
    assert cfg.monitors.watch.interval_minutes == 15


def test_missing_config_raises(tmp_path: Path) -> None:
    missing = tmp_path / "nope.yaml"
    with pytest.raises(FileNotFoundError):
        load_config(missing)
