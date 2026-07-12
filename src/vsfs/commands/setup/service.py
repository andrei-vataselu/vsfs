from __future__ import annotations

from dataclasses import dataclass

import typer

from vsfs.commands.setup.wizard import SetupWizardOptions
from vsfs.configuration.schema import (
    AgentsConfig,
    AwsConfig,
    AwsDeployConfig,
    MemoryConfig,
    MonitorsConfig,
    Neo4jStorageConfig,
    RepoConfig,
    StorageConfig,
    TenantConfig,
    VsfsConfig,
)
from vsfs.core.context import AppContext
from vsfs.core.events import ConfigWritten
from vsfs.core.protocols import ConfigWriterPort
from vsfs.core.setup_defaults import SetupDefaultsService


@dataclass
class SetupWizardService:
    """Setup use-case — builds and persists vsfs.yaml (single responsibility)."""

    setup_defaults: SetupDefaultsService
    config_writer: ConfigWriterPort
    ctx: AppContext

    def dev_defaults(self) -> dict[str, object]:
        return self.setup_defaults.dev_defaults()

    def run(self, opts: SetupWizardOptions) -> VsfsConfig:
        target = opts.config_path.expanduser().resolve()
        if target.is_file() and not opts.force:
            raise FileExistsError(f"Config already exists at {target}; use --force to overwrite.")

        working = SetupWizardOptions(
            config_path=target,
            dev=opts.dev,
            non_interactive=opts.non_interactive,
            force=opts.force,
            tenant_id=opts.tenant_id,
            tenant_name=opts.tenant_name,
            neo4j_uri=opts.neo4j_uri,
            aws_deploy_enabled=opts.aws_deploy_enabled,
            aws_region=opts.aws_region,
            stack_name=opts.stack_name,
            environment_name=opts.environment_name,
            repos=list(opts.repos),
        )

        if not opts.non_interactive:
            self._prompt_interactive(working)

        cfg = self._build_config(working)
        self.config_writer.write(cfg, target)
        self.ctx.events.publish(
            ConfigWritten(path=str(target), tenant_id=cfg.tenant.id),
        )
        return cfg

    def _prompt_interactive(self, working: SetupWizardOptions) -> None:
        base = (
            self.setup_defaults.profile("dev").as_dict()
            if working.dev
            else self.setup_defaults.base_defaults().as_dict()
        )
        working.tenant_id = typer.prompt(
            "Tenant ID",
            default=working.tenant_id or str(base.get("tenant_id", "my-tenant")),
        )
        working.tenant_name = typer.prompt(
            "Tenant name",
            default=working.tenant_name or str(base.get("tenant_name", working.tenant_id)),
        )
        working.neo4j_uri = typer.prompt(
            "Neo4j Bolt URI",
            default=working.neo4j_uri or str(base.get("neo4j_uri", "bolt://localhost:7687")),
        )
        aws_default = bool(base.get("aws_deploy_enabled", False))
        working.aws_deploy_enabled = typer.confirm("Enable AWS deploy?", default=aws_default)
        if working.aws_deploy_enabled:
            working.aws_region = typer.prompt(
                "AWS region",
                default=working.aws_region or str(base.get("aws_region", "us-east-1")),
            )
            default_stack = working.stack_name or f"vsfs-{working.tenant_id}"
            working.stack_name = typer.prompt("CloudFormation stack name", default=default_stack)
            working.environment_name = typer.prompt(
                "Environment tag",
                default=working.environment_name or str(base.get("environment_name", "dev")),
            )
        working.repos = _prompt_repos_interactive()

    def _build_config(self, opts: SetupWizardOptions) -> VsfsConfig:
        defaults = (
            self.setup_defaults.profile("dev").as_dict()
            if opts.dev
            else self.setup_defaults.base_defaults().as_dict()
        )
        tenant_id = opts.tenant_id or str(defaults.get("tenant_id", "my-tenant"))
        tenant_name = opts.tenant_name or str(defaults.get("tenant_name", tenant_id))
        neo4j_uri = opts.neo4j_uri or str(defaults.get("neo4j_uri", "bolt://localhost:7687"))

        if opts.aws_deploy_enabled is None:
            aws_enabled = bool(defaults.get("aws_deploy_enabled", False))
        else:
            aws_enabled = opts.aws_deploy_enabled

        aws_region = opts.aws_region or str(defaults.get("aws_region", "us-east-1"))
        stack_name = opts.stack_name or str(
            defaults.get("stack_name", f"vsfs-{tenant_id.replace('_', '-')}")
        )
        environment_name = opts.environment_name or str(defaults.get("environment_name", "dev"))

        deploy = AwsDeployConfig(
            enabled=aws_enabled,
            region=aws_region,
            stack_name=stack_name,
            parameters={
                "TenantId": tenant_id,
                "EnvironmentName": environment_name,
            },
            tags={
                "project": "vsfs",
                "environment": environment_name,
            },
        )

        return VsfsConfig(
            tenant=TenantConfig(id=tenant_id, name=tenant_name),
            storage=StorageConfig(
                neo4j=Neo4jStorageConfig(
                    uri=neo4j_uri,
                    user="neo4j",
                    password_env="NEO4J_PASSWORD",
                    database="neo4j",
                )
            ),
            memory=MemoryConfig(enabled=True, max_context_tokens=8192),
            repos=list(opts.repos),
            monitors=MonitorsConfig(),
            agents=AgentsConfig(bedrock_region=aws_region, agents=[]),
            aws=AwsConfig(deploy=deploy),
        )


def _prompt_repos_interactive() -> list[RepoConfig]:
    repos: list[RepoConfig] = []
    if not typer.confirm("Add repositories now?", default=False):
        return repos
    while True:
        name = typer.prompt("Repository name")
        path = typer.prompt("Repository path", default=f"./repos/{name}")
        scanners_raw = typer.prompt(
            "Scanners (comma-separated, empty for none)",
            default="",
            show_default=False,
        )
        scanners = [s.strip() for s in scanners_raw.split(",") if s.strip()]
        repos.append(RepoConfig(name=name, path=path, scanners=scanners))
        if not typer.confirm("Add another repository?", default=False):
            break
    return repos
