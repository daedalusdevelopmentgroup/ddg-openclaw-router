import json

from ddg_openclaw_router.installer import install, uninstall


def test_install_adds_provider_and_default(tmp_path):
    cfg = tmp_path / "models.json"
    r = install(config_path=str(cfg))
    d = json.loads(cfg.read_text())
    assert "ddg" in d["providers"]
    assert d["agents"]["defaults"]["model"]["primary"] == "ddg/auto"
    assert r["set_default"] is True


def test_polite_when_default_set(tmp_path):
    cfg = tmp_path / "models.json"
    cfg.write_text(json.dumps({"agents": {"defaults": {"model": {"primary": "x/y"}}}}))
    r = install(config_path=str(cfg))
    assert json.loads(cfg.read_text())["agents"]["defaults"]["model"]["primary"] == "x/y"
    assert r["set_default"] is False


def test_preserves_existing_providers(tmp_path):
    cfg = tmp_path / "models.json"
    cfg.write_text(json.dumps({"providers": {"openai": {}}}))
    install(config_path=str(cfg))
    d = json.loads(cfg.read_text())
    assert "openai" in d["providers"] and "ddg" in d["providers"]


def test_uninstall_removes_ddg(tmp_path):
    cfg = tmp_path / "models.json"
    install(config_path=str(cfg))
    uninstall(config_path=str(cfg))
    assert "ddg" not in json.loads(cfg.read_text()).get("providers", {})
