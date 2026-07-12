from __future__ import annotations

from difflib import get_close_matches

import click
from typer.core import TyperGroup

from vsfs.core.events import EventBus, UnknownCommandTyped
from vsfs.core.models import SuggestionPolicy


class SuggestingGroup(TyperGroup):
    """Typer group that suggests similar command names when the user mistypes."""

    suggestion_policy: SuggestionPolicy = SuggestionPolicy(max_matches=3, cutoff=0.55)
    event_bus: EventBus | None = None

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
        hint = _format_suggestion(cmd_name, matches)
        ctx.fail(hint)


def _format_suggestion(typed: str, matches: list[str]) -> str:
    if not matches:
        return f"No such command '{typed}'."
    if len(matches) == 1:
        return f"No such command '{typed}'. Did you mean '{matches[0]}'?"
    joined = ", ".join(f"'{name}'" for name in matches)
    return f"No such command '{typed}'. Did you mean: {joined}?"


def configured_group(
    policy: SuggestionPolicy,
    bus: EventBus | None = None,
) -> type[SuggestingGroup]:
    """Build a Typer group class bound to packaged suggestion policy and observers."""

    class _ConfiguredSuggestingGroup(SuggestingGroup):
        suggestion_policy = policy
        event_bus = bus

    return _ConfiguredSuggestingGroup
