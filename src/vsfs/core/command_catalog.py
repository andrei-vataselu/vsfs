from __future__ import annotations

from typing import Any

from vsfs.core.models import (
    CatalogPolicy,
    CommandRecord,
    DomainDefinition,
    PrefixRule,
    SuggestionPolicy,
)
from vsfs.core.package_data import PackageDataLoader
from vsfs.core.protocols import PackageDataSource


class CatalogPolicyService:
    def __init__(
        self,
        loader: PackageDataSource,
        policy_path: str = "catalog-policy.yaml",
    ) -> None:
        self._loader = loader
        self._policy_path = policy_path
        self._policy: CatalogPolicy | None = None

    def get_policy(self) -> CatalogPolicy:
        if self._policy is not None:
            return self._policy

        raw = self._loader.load_yaml(self._policy_path)["catalog"]
        suggestion_raw = raw.get("suggestion", {})
        prefix_rules = tuple(
            PrefixRule(prefix=str(item["prefix"]), domain=str(item["domain"]))
            for item in raw.get("prefix_rules", [])
            if isinstance(item, dict)
        )
        self._policy = CatalogPolicy(
            valid_statuses=frozenset(str(s) for s in raw.get("valid_statuses", [])),
            fallback_domain=str(raw.get("fallback_domain", "other")),
            prefix_rules=prefix_rules,
            suggestion=SuggestionPolicy(
                max_matches=int(suggestion_raw.get("max_matches", 3)),
                cutoff=float(suggestion_raw.get("cutoff", 0.55)),
            ),
            status_styles={
                str(key): str(value)
                for key, value in (raw.get("status_styles") or {}).items()
            },
        )
        return self._policy


class DomainRegistry:
    def __init__(
        self,
        loader: PackageDataSource,
        domains_path: str = "domains.yaml",
    ) -> None:
        self._loader = loader
        self._domains_path = domains_path
        self._domains: tuple[DomainDefinition, ...] | None = None

    def list_domains(self) -> list[DomainDefinition]:
        return list(self.load_domains())

    def load_domains(self) -> tuple[DomainDefinition, ...]:
        if self._domains is not None:
            return self._domains

        raw_items = self._loader.load_yaml_with_list_sources(self._domains_path, "domains").get(
            "domains", []
        )
        if not isinstance(raw_items, list):
            raise ValueError("domains.yaml must contain a top-level 'domains' list")

        domains: list[DomainDefinition] = []
        seen_ids: set[str] = set()
        for entry in raw_items:
            if not isinstance(entry, dict):
                raise ValueError("each domain entry must be a mapping")
            domain_id = str(entry["id"]).strip()
            if domain_id in seen_ids:
                raise ValueError(f"duplicate domain id: {domain_id!r}")
            seen_ids.add(domain_id)
            domains.append(
                DomainDefinition(
                    id=domain_id,
                    label=str(entry.get("label", entry["id"])).strip(),
                    order=int(entry.get("order", 0)),
                    cli_module=str(entry["cli_module"]).strip(),
                )
            )
        self._domains = tuple(sorted(domains, key=lambda item: item.order))
        return self._domains

    def cli_modules(self) -> list[str]:
        return [domain.cli_module for domain in self.load_domains()]


class CommandCatalog:
    def __init__(
        self,
        loader: PackageDataSource,
        policy_service: CatalogPolicyService,
        registry_path: str = "command-registry.yaml",
    ) -> None:
        self._loader = loader
        self._policy_service = policy_service
        self._registry_path = registry_path
        self._records: tuple[CommandRecord, ...] | None = None

    def registry_path(self) -> str:
        return self._registry_path

    def resolve_path(self) -> Any:
        return self._loader.resolve_path(self._registry_path)

    def resolve_domain(self, command: str, explicit: str | None) -> str:
        if explicit:
            return explicit.strip()
        policy = self._policy_service.get_policy()
        for rule in policy.prefix_rules:
            if command.startswith(rule.prefix):
                return rule.domain
        return policy.fallback_domain

    def load(self) -> tuple[CommandRecord, ...]:
        if self._records is not None:
            return self._records

        policy = self._policy_service.get_policy()
        raw = self._loader.load_yaml_with_list_sources(self._registry_path, "commands")
        items = raw.get("commands")
        if not isinstance(items, list):
            raise ValueError("command-registry.yaml must contain a top-level 'commands' list")

        records: list[CommandRecord] = []
        seen_commands: set[str] = set()
        for entry in items:
            if not isinstance(entry, dict):
                raise ValueError("each command entry must be a mapping")
            command = str(entry["command"]).strip()
            if command in seen_commands:
                raise ValueError(f"duplicate command: {command!r}")
            seen_commands.add(command)
            status = str(entry["status"]).strip()
            if status not in policy.valid_statuses:
                raise ValueError(f"invalid status for {command!r}: {status}")
            planned = entry.get("planned_version")
            planned_version = None if planned in (None, "null") else str(planned)
            description = str(entry.get("description", "")).strip()
            notes_raw = entry.get("notes")
            notes = None if notes_raw in (None, "null") else str(notes_raw)
            domain_raw = entry.get("domain")
            explicit_domain = None if domain_raw in (None, "null") else str(domain_raw)
            records.append(
                CommandRecord(
                    command=command,
                    domain=self.resolve_domain(command, explicit_domain),
                    status=status,
                    planned_version=planned_version,
                    description=description,
                    notes=notes,
                )
            )
        self._records = tuple(records)
        return self._records

    def list_commands(self) -> list[CommandRecord]:
        return list(self.load())


def build_command_catalog(loader: PackageDataSource | None = None) -> CommandCatalog:
    data_loader = loader or PackageDataLoader()
    policy_service = CatalogPolicyService(data_loader)
    return CommandCatalog(data_loader, policy_service)
