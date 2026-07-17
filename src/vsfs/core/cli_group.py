from __future__ import annotations

from difflib import get_close_matches
from typing import Any

import click
import typer
from typer.core import TyperGroup

from vsfs.core.events import EventBus, UnknownCommandTyped
from vsfs.core.models import SuggestionPolicy


class SuggestingGroup(TyperGroup):
    suggestion_policy: SuggestionPolicy = SuggestionPolicy(max_matches=3, cutoff=0.55)
    event_bus: EventBus | None = None

    def invoke(self, ctx: click.Context) -> Any:
        # Default behaviour for every command: leave two blank lines after its
        # output so the shell prompt never sits flush against the results.
        try:
            result = super().invoke(ctx)
        except (typer.Exit, SystemExit):
            self._emit_trailing_spacing(ctx)
            raise
        else:
            self._emit_trailing_spacing(ctx)
            return result

    @staticmethod
    def _emit_trailing_spacing(ctx: click.Context) -> None:
        # Only the root invocation emits, so nested sub-apps never stack the spacing.
        if ctx.parent is not None:
            return
        from vsfs.core.console import cli_console

        cli_console().line(2)

    def get_command(self, ctx: click.Context, cmd_name: str) -> click.Command | None:
        cmd = super().get_command(ctx, cmd_name)
        if cmd is not None:
            return cmd

        candidates = self.list_commands(ctx)
        policy = self.suggestion_policy
        matches = get_close_matches(
            cmd_name,
            candidates,
            n=policy.max_matches,
            cutoff=policy.cutoff,
        )
        if self.event_bus is not None:
            self.event_bus.publish(
                UnknownCommandTyped(typed=cmd_name, suggestions=tuple(matches)),
            )
        # Let Click render its built-in suggestion wording once.
        ctx.fail(f"No such command '{cmd_name}'.")



def configured_group(
    policy: SuggestionPolicy,
    bus: EventBus | None = None,
) -> type[SuggestingGroup]:
    class _ConfiguredSuggestingGroup(SuggestingGroup):
        suggestion_policy = policy
        event_bus = bus

    return _ConfiguredSuggestingGroup
