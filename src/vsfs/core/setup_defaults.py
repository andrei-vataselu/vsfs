from __future__ import annotations

from vsfs.core.models import SetupDefaultsProfile
from vsfs.core.protocols import PackageDataSource


class SetupDefaultsService:
    def __init__(
        self,
        loader: PackageDataSource,
        defaults_path: str = "setup-defaults.yaml",
    ) -> None:
        self._loader = loader
        self._defaults_path = defaults_path

    def _parse_profile(self, raw: dict) -> SetupDefaultsProfile:
        tenant_id = str(raw["tenant_id"])
        tenant_name = raw.get("tenant_name")
        return SetupDefaultsProfile(
            tenant_id=tenant_id,
            tenant_name=None if tenant_name in (None, "null") else str(tenant_name),
            neo4j_uri=str(raw.get("neo4j_uri", "bolt://localhost:7687")),
            aws_deploy_enabled=bool(raw.get("aws_deploy_enabled", False)),
            aws_region=str(raw.get("aws_region", "us-east-1")),
            stack_name=None if raw.get("stack_name") in (None, "null") else str(raw["stack_name"]),
            environment_name=str(raw.get("environment_name", "dev")),
        )

    def profile(self, name: str) -> SetupDefaultsProfile:
        profiles = self._loader.load_yaml(self._defaults_path).get("profiles", {})
        if name not in profiles:
            raise KeyError(f"unknown setup profile: {name!r}")
        raw = profiles[name]
        if not isinstance(raw, dict):
            raise ValueError(f"setup profile {name!r} must be a mapping")
        return self._parse_profile(raw)

    def base_defaults(self) -> SetupDefaultsProfile:
        raw = self._loader.load_yaml(self._defaults_path).get("defaults", {})
        if not isinstance(raw, dict):
            raise ValueError("setup-defaults.yaml 'defaults' must be a mapping")
        return self._parse_profile(raw)

    def create_environment_profile(self, *, dev: bool) -> SetupDefaultsProfile:
        if dev:
            return self.profile("dev")
        return self.base_defaults()

    def dev_defaults(self) -> dict[str, object]:
        return self.profile("dev").as_dict()
