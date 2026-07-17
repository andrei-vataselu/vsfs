def test_uv_lock_committed_and_wrappers_removed() -> None:
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    assert (root / "uv.lock").is_file()
    assert (root / "pyproject.toml").is_file()

    scripts = root / "src" / "scripts"
    assert (scripts / "dev_watch.py").is_file()
    for legacy in ("build.py", "install_release.py", "build_and_run.py", "_paths.py", "tag_release.py"):
        assert not (scripts / legacy).exists(), f"custom packaging script should be removed: {legacy}"


def test_hatch_wheel_packages_only_src_vsfs() -> None:
    from pathlib import Path

    import tomllib

    root = Path(__file__).resolve().parents[1]
    data = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    wheel = data["tool"]["hatch"]["build"]["targets"]["wheel"]
    assert wheel["packages"] == ["src/vsfs"]
    force = wheel.get("force-include", {})
    assert force.get("vsfs.yaml.example") == "vsfs.yaml.example"
    assert force.get("src/vsfs/data/command-registry.yaml") == "vsfs/data/command-registry.yaml"


def test_hatch_vcs_configured() -> None:
    from pathlib import Path

    import tomllib

    root = Path(__file__).resolve().parents[1]
    data = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    assert "hatch-vcs" in data["build-system"]["requires"]
    assert data["tool"]["hatch"]["version"]["source"] == "vcs"
