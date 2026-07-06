"""Make DDG the default provider in Pi / OpenClaw (which is built on Pi).

Mirrors ClawRouter: merge a `ddg` provider (pointing at the local ddg-router that
auto-pays x402) into Pi's `~/.pi/agent/models.json`, and set it as the default
model — but only if the user hasn't already set one ("aggressive but polite").

    pip install ddg-openclaw-router ddg-router
    ddg-router &                    # start the paying proxy (free-trial by default)
    ddg-openclaw-router install     # writes the config; DDG is now the default
    ddg-openclaw-router uninstall   # removes the ddg provider + reverts default
"""
from __future__ import annotations

import json
import os
import shutil
import time
from pathlib import Path

ROUTER_URL = os.environ.get("DDG_BASE_URL", "http://127.0.0.1:4020/v1")
DEFAULT_MODEL_ID = "ddg/auto"

DDG_PROVIDER = {
    "baseUrl": ROUTER_URL,
    "api": "openai-completions",
    "apiKey": "${DDG_API_KEY:-x402-router}",
    "models": [
        {"id": "auto", "name": "DDG Auto (routed, x402)", "reasoning": True, "input": ["text"]},
        {"id": "nano", "name": "DDG Nano (cheap)", "reasoning": False, "input": ["text"]},
        {"id": "glm-4.5-air", "name": "DDG GLM-4.5-Air", "reasoning": True, "input": ["text"]},
    ],
}


def _models_path(config_path: str | None = None) -> Path:
    if config_path:
        return Path(config_path)
    base = Path(os.environ.get("PI_HOME") or (Path.home() / ".pi"))
    return base / "agent" / "models.json"


def _load(p: Path) -> dict:
    if p.exists():
        try:
            return json.loads(p.read_text() or "{}")
        except json.JSONDecodeError:
            return {}
    return {}


def install(config_path: str | None = None, set_default: bool = True) -> dict:
    p = _models_path(config_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        shutil.copy2(p, f"{p}.bak.{int(time.time())}")
    cfg = _load(p)
    cfg.setdefault("providers", {})["ddg"] = DDG_PROVIDER
    result = {"config": str(p), "provider_added": True, "set_default": False}
    if set_default:
        model = cfg.setdefault("agents", {}).setdefault("defaults", {}).setdefault("model", {})
        if not model.get("primary"):  # polite: only if unset
            model["primary"] = DEFAULT_MODEL_ID
            result["set_default"] = True
    p.write_text(json.dumps(cfg, indent=2) + "\n")
    return result


def uninstall(config_path: str | None = None) -> dict:
    p = _models_path(config_path)
    cfg = _load(p)
    changed = cfg.get("providers", {}).pop("ddg", None) is not None
    model = cfg.get("agents", {}).get("defaults", {}).get("model", {})
    if model.get("primary") == DEFAULT_MODEL_ID:
        model.pop("primary", None)
    p.write_text(json.dumps(cfg, indent=2) + "\n")
    return {"config": str(p), "removed": changed}
