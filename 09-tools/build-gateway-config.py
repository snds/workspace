#!/usr/bin/env python3
"""
build-gateway-config.py

Generates LiteLLM's config and caps.json from 02-shared-references/model-gateway.json, and refuses
a registry where an alias has no fallback or no spend cap. Clients ask for aliases; the output
expands each one into a deployment, so swapping a physical model changes nothing downstream.

The config lives where it deploys from, in the snds/warpcore repo. It holds no secrets: keys and
addresses are os.environ references, filled from the server's deploy/gateway/.env.

Usage:
    python 09-tools/build-gateway-config.py --out <warpcore>/deploy/gateway/litellm.yaml
    python 09-tools/build-gateway-config.py --out <same path> --check   # fail on drift
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent.parent
REGISTRY = WORKSPACE / "02-shared-references" / "model-gateway.json"

BACKENDS = {
    # A desktop that's off or gaming refuses or times out, and the alias moves to its fallback.
    # A cold model can take a while to load, so the first chunk gets 2 minutes.
    "desktop": {"api_base": "os.environ/OLLAMA_API_BASE", "stream_timeout": 120, "input_cost_per_token": 0, "output_cost_per_token": 0},
    "anthropic": {"api_key": "os.environ/ANTHROPIC_API_KEY"},
}


def validate(registry: dict) -> list[str]:
    errors = []
    physical = registry.get("physical", {})
    for name, entry in physical.items():
        if entry.get("backend") not in BACKENDS:
            errors.append(f"physical {name}: unknown backend {entry.get('backend')!r}")
    for name, alias in registry.get("aliases", {}).items():
        for field in ("route", "fallback"):
            if alias.get(field) not in physical:
                errors.append(f"alias {name}: {field} {alias.get(field)!r} isn't a physical model")
        cap = alias.get("daily_cap_usd")
        if not isinstance(cap, (int, float)) or cap <= 0:
            errors.append(f"alias {name}: needs a daily_cap_usd above zero")
        if not alias.get("description"):
            errors.append(f"alias {name}: needs a description, which the alias picker shows")
    for name, provider in registry.get("hosted_providers", {}).items():
        for field in ("verify_url", "keys_url"):
            if not str(provider.get(field, "")).startswith("https://"):
                errors.append(f"hosted provider {name}: {field} must be https")
        for route, hosted in provider.get("models", {}).items():
            if route not in physical:
                errors.append(f"hosted provider {name}: {route} isn't a physical model")
            for field in ("input_per_m", "output_per_m"):
                # A model with no price costs $0 as far as a cap can see.
                if not isinstance(hosted.get(field), (int, float)) or hosted[field] <= 0:
                    errors.append(f"hosted provider {name}: {route} needs a {field} above zero")
        for alias_name, alias in registry.get("aliases", {}).items():
            route = alias.get("route")
            if physical.get(route, {}).get("backend") == "desktop" and route not in provider.get("models", {}):
                errors.append(f"hosted provider {name}: nothing to run alias {alias_name}'s {route}")
    caps = registry.get("caps", {})
    if not 0 <= caps.get("key_daily_usd", -1) <= 50:
        errors.append("caps.key_daily_usd must be 0 to 50 (dec-02)")
    if not 0 <= caps.get("task_usd", -1) <= 10:
        errors.append("caps.task_usd must be 0 to 10 (dec-02)")
    return errors


def deployment(name: str, physical: dict, label: str) -> dict:
    entry = physical[name]
    return {
        "model_name": label,
        # `params` belongs to this one physical model, so the alias's fallbacks don't inherit it.
        "litellm_params": {"model": entry["model"], **BACKENDS[entry["backend"]], **entry.get("params", {})},
        "model_info": {"physical_model": name},
    }


def build(registry: dict) -> str:
    physical, aliases = registry["physical"], registry["aliases"]
    # An alias's own fallback entry, so a client that only holds aliases can't name it directly.
    models = []
    fallbacks = []
    for name, alias in aliases.items():
        models.append(deployment(alias["route"], physical, name))
        if alias["fallback"] != alias["route"]:
            models.append(deployment(alias["fallback"], physical, f"{name}-fallback"))
            # {name}-hosted holds whatever's connected in Warpcore's settings, kept in the gateway's
            # database. LiteLLM skips an empty group, so with nothing connected this goes to Claude.
            hosted = [f"{name}-hosted"] if physical[alias["route"]]["backend"] == "desktop" else []
            fallbacks.append({name: [*hosted, f"{name}-fallback"]})
    config = {
        "model_list": models,
        "router_settings": {
            "fallbacks": fallbacks,
            # One failure is enough: the desktop being down isn't going to pass in a retry.
            "num_retries": 0,
            "allowed_fails": 1,
            "cooldown_time": 60,
        },
        "litellm_settings": {"drop_params": True, "telemetry": False},
        "general_settings": {
            "master_key": "os.environ/LITELLM_MASTER_KEY",
            "database_url": "os.environ/DATABASE_URL",
            "store_prompts_in_spend_logs": False,
        },
    }
    header = "# Generated by 09-tools/build-gateway-config.py from model-gateway.json in the workspace. Don't edit.\n"
    return header + json.dumps(config, indent=2) + "\n"


def build_caps(registry: dict) -> str:
    """What deploy/gateway/keys.py issues: one key per alias with its cap, under one overall cap."""
    return json.dumps({
        "daily_usd": registry["caps"]["key_daily_usd"],
        "aliases": {name: alias["daily_cap_usd"] for name, alias in registry["aliases"].items()},
    }, indent=2) + "\n"


def build_aliases(registry: dict) -> str:
    """What Warpcore's alias picker shows. No secrets: the API serves it to signed-in viewers."""
    physical = registry["physical"]
    return json.dumps({
        name: {
            "description": alias["description"],
            "model": physical[alias["route"]]["model"],
            "fallback": physical[alias["fallback"]]["model"],
        }
        for name, alias in registry["aliases"].items()
    }, indent=2) + "\n"


def build_providers(registry: dict) -> str:
    """What apps/provider-admin may connect, and nothing else. No secrets: keys arrive from the settings screen."""
    physical = registry["physical"]
    local = {n: a for n, a in registry["aliases"].items() if physical[a["route"]]["backend"] == "desktop"}
    return json.dumps({
        name: {
            "label": provider["label"],
            "keysUrl": provider["keys_url"],
            "verifyUrl": provider["verify_url"],
            "deployments": [
                {
                    "alias": alias_name,
                    "model": provider["models"][alias["route"]]["model"],
                    "inputCostPerToken": round(provider["models"][alias["route"]]["input_per_m"] / 1_000_000, 12),
                    "outputCostPerToken": round(provider["models"][alias["route"]]["output_per_m"] / 1_000_000, 12),
                }
                for alias_name, alias in local.items()
            ],
        }
        for name, provider in registry.get("hosted_providers", {}).items()
    }, indent=2) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--check", action="store_true", help="fail if --out differs from the registry")
    args = parser.parse_args()

    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    errors = validate(registry)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    outputs = {
        args.out: build(registry),
        args.out.with_name("caps.json"): build_caps(registry),
        args.out.with_name("aliases.json"): build_aliases(registry),
        args.out.with_name("providers.json"): build_providers(registry),
    }
    if args.check:
        stale = [p for p, text in outputs.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
        for path in stale:
            print(f"{path} is out of date; run without --check", file=sys.stderr)
        return 1 if stale else 0
    for path, text in outputs.items():
        path.write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
