from __future__ import annotations

import pytest

from vsfs.core.container import AppContainer, get_container, reset_container
from vsfs.core.package_data import PackageDataLoader


@pytest.fixture(autouse=True)
def _reset_di_container() -> None:
    reset_container()
    yield
    reset_container()


def test_catalog_policy_loaded_from_yaml() -> None:
    container = get_container()
    policy = container.catalog_policy.get_policy()
    assert "implemented" in policy.valid_statuses
    assert policy.suggestion.max_matches == 3
    assert policy.status_styles["stub"] == "yellow"


def test_domains_loaded_from_yaml() -> None:
    container = get_container()
    domains = container.domain_registry.list_domains()
    ids = [domain.id for domain in domains]
    assert ids == ["setup", "meta", "auth", "infra", "scanning", "agents", "governance"]
    assert domains[0].cli_module == "vsfs.commands.setup"


def test_command_catalog_requires_domain_or_prefix_rule() -> None:
    container = get_container()
    records = container.command_catalog.list_commands()
    setup = next(record for record in records if record.command == "setup")
    assert setup.domain == "setup"
    aws_deploy = next(record for record in records if record.command == "aws deploy")
    assert aws_deploy.domain == "infra"


def test_setup_defaults_loaded_from_yaml() -> None:
    defaults = get_container().setup_defaults.dev_defaults()
    assert defaults["tenant_id"] == "dev-local"
    assert defaults["neo4j_uri"] == "bolt://localhost:7687"


def test_domain_inference_uses_prefix_rules_from_policy(tmp_path) -> None:
    data_root = tmp_path / "data"
    data_root.mkdir()
    (data_root / "catalog-policy.yaml").write_text(
        """
catalog:
  valid_statuses: [implemented]
  fallback_domain: other
  prefix_rules:
    - prefix: "custom "
      domain: custom-domain
  suggestion:
    max_matches: 1
    cutoff: 0.5
  status_styles: {}
""".strip(),
        encoding="utf-8",
    )
    (data_root / "command-registry.yaml").write_text(
        """
commands:
  - command: custom alpha
    status: implemented
    description: test
""".strip(),
        encoding="utf-8",
    )
    (data_root / "domains.yaml").write_text(
        """
domains:
  - id: custom-domain
    label: Custom
    order: 1
    cli_module: vsfs.commands.meta
""".strip(),
        encoding="utf-8",
    )

    (data_root / "setup-defaults.yaml").write_text(
        "profiles:\n  dev:\n    tenant_id: x\n",
        encoding="utf-8",
    )

    loader = PackageDataLoader(fallback_root=data_root, local_only=True)
    container = AppContainer(loader, observe_events=False)
    records = container.command_catalog.list_commands()
    assert records[0].domain == "custom-domain"


def test_source_manifest_cycle_is_rejected(tmp_path) -> None:
    data_root = tmp_path / "data"
    data_root.mkdir()
    (data_root / "a.yaml").write_text(
        "sources:\n"
        "  - b.yaml\n"
        "commands: []\n",
        encoding="utf-8",
    )
    (data_root / "b.yaml").write_text(
        "sources:\n"
        "  - a.yaml\n"
        "commands: []\n",
        encoding="utf-8",
    )
    loader = PackageDataLoader(fallback_root=data_root, local_only=True)
    with pytest.raises(ValueError, match="source cycle"):
        loader.load_yaml_with_list_sources("a.yaml", "commands")


def test_command_registry_supports_source_manifest(tmp_path) -> None:
        data_root = tmp_path / "data"
        data_root.mkdir()
        (data_root / "catalog-policy.yaml").write_text(
                "catalog:\n"
                "  valid_statuses: [implemented]\n"
                "  fallback_domain: other\n"
                "  prefix_rules: []\n"
                "  suggestion:\n"
                "    max_matches: 1\n"
                "    cutoff: 0.5\n"
                "  status_styles: {}\n",
                encoding="utf-8",
        )
        (data_root / "command-registry.yaml").write_text(
                "sources:\n"
                "  - command-registry/base.yaml\n"
                "  - command-registry/extra.yaml\n"
                "commands: []\n",
                encoding="utf-8",
        )
        command_dir = data_root / "command-registry"
        command_dir.mkdir()
        (command_dir / "base.yaml").write_text(
                "commands:\n"
                "  - command: alpha\n"
                "    domain: setup\n"
                "    status: implemented\n"
                "    description: alpha\n",
                encoding="utf-8",
        )
        (command_dir / "extra.yaml").write_text(
                "commands:\n"
                "  - command: beta\n"
                "    domain: setup\n"
                "    status: implemented\n"
                "    description: beta\n",
                encoding="utf-8",
        )
        (data_root / "domains.yaml").write_text(
                "domains:\n"
                "  - id: setup\n"
                "    label: Setup\n"
                "    order: 1\n"
                "    cli_module: vsfs.commands.setup\n",
                encoding="utf-8",
        )
        (data_root / "setup-defaults.yaml").write_text(
                "profiles:\n  dev:\n    tenant_id: x\n",
                encoding="utf-8",
        )

        loader = PackageDataLoader(fallback_root=data_root, local_only=True)
        container = AppContainer(loader, observe_events=False)
        commands = [record.command for record in container.command_catalog.list_commands()]
        assert commands == ["alpha", "beta"]


def test_domains_support_source_manifest(tmp_path) -> None:
        data_root = tmp_path / "data"
        data_root.mkdir()
        (data_root / "catalog-policy.yaml").write_text(
                "catalog:\n"
                "  valid_statuses: [implemented]\n"
                "  fallback_domain: other\n"
                "  prefix_rules: []\n"
                "  suggestion:\n"
                "    max_matches: 1\n"
                "    cutoff: 0.5\n"
                "  status_styles: {}\n",
                encoding="utf-8",
        )
        (data_root / "command-registry.yaml").write_text(
                "commands:\n"
                "  - command: alpha\n"
                "    domain: alpha\n"
                "    status: implemented\n"
                "    description: alpha\n",
                encoding="utf-8",
        )
        (data_root / "domains.yaml").write_text(
                "sources:\n"
                "  - domains/10-alpha.yaml\n"
                "  - domains/20-beta.yaml\n"
                "domains: []\n",
                encoding="utf-8",
        )
        domain_dir = data_root / "domains"
        domain_dir.mkdir()
        (domain_dir / "10-alpha.yaml").write_text(
                "domains:\n"
                "  - id: alpha\n"
                "    label: Alpha\n"
                "    order: 10\n"
                "    cli_module: vsfs.commands.meta\n",
                encoding="utf-8",
        )
        (domain_dir / "20-beta.yaml").write_text(
                "domains:\n"
                "  - id: beta\n"
                "    label: Beta\n"
                "    order: 20\n"
                "    cli_module: vsfs.commands.meta\n",
                encoding="utf-8",
        )
        (data_root / "setup-defaults.yaml").write_text(
                "profiles:\n  dev:\n    tenant_id: x\n",
                encoding="utf-8",
        )

        loader = PackageDataLoader(fallback_root=data_root, local_only=True)
        container = AppContainer(loader, observe_events=False)
        domain_ids = [domain.id for domain in container.domain_registry.list_domains()]
        assert domain_ids == ["alpha", "beta"]


def test_duplicate_domains_are_rejected(tmp_path) -> None:
        data_root = tmp_path / "data"
        data_root.mkdir()
        (data_root / "catalog-policy.yaml").write_text(
                "catalog:\n"
                "  valid_statuses: [implemented]\n"
                "  fallback_domain: other\n"
                "  prefix_rules: []\n"
                "  suggestion:\n"
                "    max_matches: 1\n"
                "    cutoff: 0.5\n"
                "  status_styles: {}\n",
                encoding="utf-8",
        )
        (data_root / "command-registry.yaml").write_text(
                "commands:\n"
                "  - command: alpha\n"
                "    domain: alpha\n"
                "    status: implemented\n"
                "    description: alpha\n",
                encoding="utf-8",
        )
        (data_root / "domains.yaml").write_text(
                "domains:\n"
                "  - id: alpha\n"
                "    label: Alpha\n"
                "    order: 10\n"
                "    cli_module: vsfs.commands.meta\n"
                "  - id: alpha\n"
                "    label: Alpha2\n"
                "    order: 20\n"
                "    cli_module: vsfs.commands.meta\n",
                encoding="utf-8",
        )
        (data_root / "setup-defaults.yaml").write_text(
                "profiles:\n  dev:\n    tenant_id: x\n",
                encoding="utf-8",
        )

        loader = PackageDataLoader(fallback_root=data_root, local_only=True)
        container = AppContainer(loader, observe_events=False)
        with pytest.raises(ValueError, match="duplicate domain id"):
                container.domain_registry.list_domains()


def test_duplicate_commands_are_rejected(tmp_path) -> None:
        data_root = tmp_path / "data"
        data_root.mkdir()
        (data_root / "catalog-policy.yaml").write_text(
                "catalog:\n"
                "  valid_statuses: [implemented]\n"
                "  fallback_domain: other\n"
                "  prefix_rules: []\n"
                "  suggestion:\n"
                "    max_matches: 1\n"
                "    cutoff: 0.5\n"
                "  status_styles: {}\n",
                encoding="utf-8",
        )
        (data_root / "command-registry.yaml").write_text(
                "commands:\n"
                "  - command: alpha\n"
                "    domain: alpha\n"
                "    status: implemented\n"
                "    description: alpha\n"
                "  - command: alpha\n"
                "    domain: alpha\n"
                "    status: implemented\n"
                "    description: alpha2\n",
                encoding="utf-8",
        )
        (data_root / "domains.yaml").write_text(
                "domains:\n"
                "  - id: alpha\n"
                "    label: Alpha\n"
                "    order: 10\n"
                "    cli_module: vsfs.commands.meta\n",
                encoding="utf-8",
        )
        (data_root / "setup-defaults.yaml").write_text(
                "profiles:\n  dev:\n    tenant_id: x\n",
                encoding="utf-8",
        )

        loader = PackageDataLoader(fallback_root=data_root, local_only=True)
        container = AppContainer(loader, observe_events=False)
        with pytest.raises(ValueError, match="duplicate command"):
                container.command_catalog.list_commands()
