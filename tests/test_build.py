def test_build_script_exists() -> None:
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    scripts = root / "src" / "scripts"
    assert (scripts / "build.py").is_file()
    assert (scripts / "install_release.py").is_file()
    assert (scripts / "dev_up.py").is_file()
    assert (scripts / "dev_watch.py").is_file()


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
