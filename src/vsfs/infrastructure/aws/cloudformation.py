from __future__ import annotations

from pathlib import Path

from vsfs.core.console import cli_console

from vsfs.configuration.schema import AwsDeployConfig

console = cli_console()


class CloudFormationDeployer:
    """CloudFormation deploy adapter (boto3 integration planned)."""

    def __init__(self, deploy: AwsDeployConfig) -> None:
        self.deploy = deploy

    def template_path(self) -> Path:
        return Path(self.deploy.template_path)

    def plan(self) -> None:
        tpl = self.template_path()
        console.print(
            f"[yellow]CFN deploy placeholder[/yellow]: stack={self.deploy.stack_name} "
            f"region={self.deploy.region} template={tpl}"
        )
        if not tpl.is_file():
            console.print(f"[red]Template not found:[/red] {tpl.resolve()}")

    def deploy(self) -> None:
        self.plan()
        console.print("[dim]boto3 create_stack would run here.[/dim]")

    def status(self) -> None:
        console.print(f"[dim]Stack status for {self.deploy.stack_name} (stub).[/dim]")

    def destroy(self) -> None:
        console.print(f"[dim]Stack delete for {self.deploy.stack_name} (stub).[/dim]")
