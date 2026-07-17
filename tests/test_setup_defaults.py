from __future__ import annotations

from vsfs.core.container import get_container, reset_container


def test_create_environment_profile_dev() -> None:
    reset_container()
    svc = get_container().setup_defaults
    profile = svc.create_environment_profile(dev=True)
    assert profile.tenant_id == "dev-local"
    assert profile.aws_deploy_enabled is False


def test_create_environment_profile_base() -> None:
    reset_container()
    svc = get_container().setup_defaults
    profile = svc.create_environment_profile(dev=False)
    assert profile.tenant_id != ""
    assert isinstance(profile.aws_region, str)
