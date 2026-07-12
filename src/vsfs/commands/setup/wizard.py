from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from vsfs.configuration.schema import RepoConfig
from vsfs.core.container import get_container
from vsfs.core.context import AppContext


@dataclass
class SetupWizardOptions:
    config_path: Path
    dev: bool = False
    non_interactive: bool = False
    force: bool = False
    tenant_id: str | None = None
    tenant_name: str | None = None
    neo4j_uri: str | None = None
    aws_deploy_enabled: bool | None = None
    aws_region: str | None = None
    stack_name: str | None = None
    environment_name: str | None = None
    repos: list[RepoConfig] | None = None

    def __post_init__(self) -> None:
        if self.repos is None:
            self.repos = []


def _wizard_service(ctx: AppContext | None = None):
    from vsfs.commands.setup.service import SetupWizardService

    context = ctx or get_container().context
    return SetupWizardService(
        setup_defaults=context.setup_defaults,
        config_writer=context.config_writer,
        ctx=context,
    )


def dev_defaults(ctx: AppContext | None = None) -> dict[str, object]:
    return _wizard_service(ctx).dev_defaults()


def run_setup_wizard(opts: SetupWizardOptions, ctx: AppContext | None = None):
    return _wizard_service(ctx).run(opts)
