from __future__ import annotations

from vsfs.core import list_commands, load_command_registry


def test_command_registry_loads() -> None:
    records = list_commands()
    assert len(records) >= 18
    commands = {r.command for r in records}
    assert "setup" in commands
    assert "aws deploy" in commands
    assert "neo4j connect" in commands
    neo4j = next(r for r in records if r.command == "neo4j connect")
    assert neo4j.status == "planned"
    assert load_command_registry() == tuple(records)
