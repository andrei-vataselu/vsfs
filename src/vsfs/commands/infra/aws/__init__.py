from __future__ import annotations

import typer

from vsfs.commands.infra.aws import config_show, deploy, destroy, status
from vsfs.core.cli_group import SuggestingGroup
from vsfs.core.context import AppContext


def register(app: typer.Typer, ctx: AppContext) -> None:
    group_cls = configured_aws_group(ctx)
    aws_app = typer.Typer(
        help="AWS deployment and infrastructure.",
        cls=group_cls,
    )
    deploy.register(aws_app, ctx)
    config_show.register(aws_app, ctx)
    status.register(aws_app, ctx)
    destroy.register(aws_app, ctx)
    app.add_typer(aws_app, name="aws")


def configured_aws_group(ctx: AppContext) -> type[SuggestingGroup]:
    from vsfs.core.cli_group import configured_group

    return configured_group(
        ctx.catalog_policy.get_policy().suggestion,
        bus=ctx.events,
    )
