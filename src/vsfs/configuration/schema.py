from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, field_validator


class TenantConfig(BaseModel):
    id: str
    name: str | None = None


class Neo4jStorageConfig(BaseModel):
    uri: str
    user: str = "neo4j"
    password_env: str = "NEO4J_PASSWORD"
    database: str | None = None


class StorageConfig(BaseModel):
    neo4j: Neo4jStorageConfig


class MemoryConfig(BaseModel):
    enabled: bool = True
    embedding_model: str | None = None
    max_context_tokens: int = Field(default=8192, ge=256)


class RepoConfig(BaseModel):
    name: str
    path: str
    scanners: list[str] = Field(default_factory=list)
    default_branch: str = "main"


class MonitorScheduleConfig(BaseModel):
    cron: str | None = None
    interval_minutes: int | None = Field(default=None, ge=1)


class MonitorsConfig(BaseModel):
    watch: MonitorScheduleConfig | None = None
    scan: MonitorScheduleConfig | None = None


class AgentConfig(BaseModel):
    id: str
    enabled: bool = True
    model_id: str | None = None
    tools: list[str] = Field(default_factory=list)


class AgentsConfig(BaseModel):
    bedrock_region: str | None = None
    default_model_id: str | None = None
    agents: list[AgentConfig] = Field(default_factory=list)


class AwsDeployConfig(BaseModel):
    enabled: bool = False
    region: str = "us-east-1"
    stack_name: str = "vsfs-stack"
    template_path: str = "src/aws/cloudformation/vsfs-stack.yaml"
    parameters: dict[str, str] = Field(default_factory=dict)
    capabilities: list[str] = Field(default_factory=lambda: ["CAPABILITY_IAM"])
    tags: dict[str, str] = Field(default_factory=dict)


class AwsConfig(BaseModel):
    deploy: AwsDeployConfig = Field(default_factory=AwsDeployConfig)
    account_id: str | None = None
    profile: str | None = None


class VsfsConfig(BaseModel):
    tenant: TenantConfig
    storage: StorageConfig
    memory: MemoryConfig = Field(default_factory=MemoryConfig)
    repos: list[RepoConfig] = Field(default_factory=list)
    monitors: MonitorsConfig = Field(default_factory=MonitorsConfig)
    agents: AgentsConfig = Field(default_factory=AgentsConfig)
    aws: AwsConfig = Field(default_factory=AwsConfig)
    extra: dict[str, Any] = Field(default_factory=dict)

    @field_validator("repos", mode="before")
    @classmethod
    def _coerce_repos(cls, value: Any) -> Any:
        if value is None:
            return []
        return value
