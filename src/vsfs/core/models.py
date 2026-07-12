from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class CommandRecord:
    command: str
    domain: str
    status: str
    planned_version: str | None
    description: str
    notes: str | None = None


@dataclass(frozen=True, slots=True)
class DomainDefinition:
    id: str
    label: str
    order: int
    cli_module: str


@dataclass(frozen=True, slots=True)
class PrefixRule:
    prefix: str
    domain: str


@dataclass(frozen=True, slots=True)
class SuggestionPolicy:
    max_matches: int
    cutoff: float


@dataclass(frozen=True, slots=True)
class CatalogPolicy:
    valid_statuses: frozenset[str]
    fallback_domain: str
    prefix_rules: tuple[PrefixRule, ...]
    suggestion: SuggestionPolicy
    status_styles: dict[str, str]


@dataclass(frozen=True, slots=True)
class SetupDefaultsProfile:
    tenant_id: str
    tenant_name: str | None
    neo4j_uri: str
    aws_deploy_enabled: bool
    aws_region: str
    stack_name: str | None
    environment_name: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "tenant_id": self.tenant_id,
            "tenant_name": self.tenant_name or self.tenant_id,
            "neo4j_uri": self.neo4j_uri,
            "aws_deploy_enabled": self.aws_deploy_enabled,
            "aws_region": self.aws_region,
            "stack_name": self.stack_name or f"vsfs-{self.tenant_id.replace('_', '-')}",
            "environment_name": self.environment_name,
        }
