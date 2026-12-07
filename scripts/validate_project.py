#!/usr/bin/env python3
"""Validate an AI Agency Starter project manifest.

Run from the repository root:
    python scripts/validate_project.py
    python scripts/validate_project.py --config path/to/project.yaml
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

import yaml

ALLOWED_MODULES = {
    "web_applications", "mobile_applications", "ai_applications", "ai_agents",
    "automation", "data_science", "data_engineering", "api_integrations",
}
ALLOWED_ENVIRONMENTS = {"development", "staging", "production"}
SECRET_KEY_PARTS = ("secret", "password", "token", "api_key", "private_key", "credential")


def _is_bool(value: Any) -> bool:
    return isinstance(value, bool)


def _find_secret_fields(value: Any, path: str = "") -> list[str]:
    found: list[str] = []
    if isinstance(value, dict):
        for key, child in value.items():
            child_path = f"{path}.{key}" if path else str(key)
            if any(part in str(key).lower() for part in SECRET_KEY_PARTS):
                found.append(child_path)
            found.extend(_find_secret_fields(child, child_path))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            found.extend(_find_secret_fields(child, f"{path}[{index}]"))
    return found


def validate_project_config(data: Any) -> list[str]:
    """Return validation errors for a parsed project manifest."""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["The project manifest must contain a YAML mapping."]

    required = ("project", "deployment", "access", "security", "modules", "ai")
    for section in required:
        if section not in data:
            errors.append(f"Missing required section: {section}")
    if data.get("schema_version") != 1:
        errors.append("schema_version must be 1.")

    project = data.get("project")
    if isinstance(project, dict):
        if not isinstance(project.get("name"), str) or not project["name"].strip():
            errors.append("project.name must be a non-empty string.")
        slug = project.get("slug")
        if not isinstance(slug, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            errors.append("project.slug must be lowercase kebab-case.")
    elif "project" in data:
        errors.append("project must be a mapping.")

    deployment = data.get("deployment")
    if isinstance(deployment, dict):
        if deployment.get("mode") != "independent":
            errors.append("deployment.mode must be 'independent'. Shared client deployments are not supported.")
        if deployment.get("environment") not in ALLOWED_ENVIRONMENTS:
            errors.append("deployment.environment must be development, staging or production.")
    elif "deployment" in data:
        errors.append("deployment must be a mapping.")

    access = data.get("access")
    if isinstance(access, dict):
        for key in ("client_users", "agency_support_access"):
            if not _is_bool(access.get(key)):
                errors.append(f"access.{key} must be true or false.")
    elif "access" in data:
        errors.append("access must be a mapping.")

    security = data.get("security")
    if isinstance(security, dict):
        for key in ("authentication_required", "development_bypass", "organization_isolation"):
            if not _is_bool(security.get(key)):
                errors.append(f"security.{key} must be true or false.")
        if security.get("authentication_required") is not True:
            errors.append("security.authentication_required must be true.")
        if security.get("development_bypass") is not False:
            errors.append("security.development_bypass must be false in the project manifest.")
        if security.get("organization_isolation") is not True:
            errors.append("security.organization_isolation must be true.")
    elif "security" in data:
        errors.append("security must be a mapping.")

    modules = data.get("modules")
    if isinstance(modules, list):
        if any(not isinstance(module, str) for module in modules):
            errors.append("Every modules entry must be a string.")
        else:
            if len(modules) != len(set(modules)):
                errors.append("modules must not contain duplicates.")
            invalid = sorted(set(modules) - ALLOWED_MODULES)
            if invalid:
                errors.append("Unsupported modules: " + ", ".join(invalid))
    elif "modules" in data:
        errors.append("modules must be a list.")

    ai = data.get("ai")
    if isinstance(ai, dict):
        if not _is_bool(ai.get("enabled")):
            errors.append("ai.enabled must be true or false.")
        valid_module_names = (
            [module for module in modules if isinstance(module, str)]
            if isinstance(modules, list)
            else []
        )
        if ai.get("enabled") is True and not (
            {"ai_applications", "ai_agents"} & set(valid_module_names)
        ):
            errors.append("Enable ai_applications or ai_agents in modules when ai.enabled is true.")
    elif "ai" in data:
        errors.append("ai must be a mapping.")

    if not isinstance(data.get("integrations", []), list):
        errors.append("integrations must be a list.")

    secret_fields = _find_secret_fields(data)
    if secret_fields:
        errors.append(
            "Do not store credentials or secrets in the project manifest: "
            + ", ".join(secret_fields)
            + ". Use environment variables or a secrets manager."
        )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an AI Agency Starter project manifest.")
    parser.add_argument("--config", default="project/project.yaml")
    args = parser.parse_args()
    config_path = Path(args.config)

    if not config_path.is_file():
        print(f"Project manifest not found: {config_path}", file=sys.stderr)
        print("Copy project/project.example.yaml to project/project.yaml and configure it.")
        return 2
    try:
        data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        print(f"Invalid YAML in {config_path}: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"Unable to read {config_path}: {exc}", file=sys.stderr)
        return 2

    errors = validate_project_config(data)
    if errors:
        print("Project configuration is invalid:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(f"Project configuration is valid: {data['project']['name']}")
    print(f"Deployment: independent / {data['deployment']['environment']}")
    print("Enabled modules: " + (", ".join(data["modules"]) or "none"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
