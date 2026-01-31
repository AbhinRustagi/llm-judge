import json
import logging
import os
from datetime import datetime, timezone
from typing import Any

logger = logging.getLogger(__name__)

STORAGE_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "templates.json")


def _ensure_storage() -> None:
    path = os.path.abspath(STORAGE_PATH)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path):
        with open(path, "w") as f:
            json.dump({"templates": []}, f)


def _load() -> list[dict[str, Any]]:
    _ensure_storage()
    try:
        with open(os.path.abspath(STORAGE_PATH)) as f:
            return json.load(f).get("templates", [])
    except Exception as exc:
        logger.error("Failed to load templates: %s", exc)
        return []


def _save(templates: list[dict[str, Any]]) -> None:
    _ensure_storage()
    with open(os.path.abspath(STORAGE_PATH), "w") as f:
        json.dump({"templates": templates}, f, indent=2)


def create_template(
    name: str, domain: str, criteria: list[dict[str, Any]], description: str = ""
) -> dict[str, Any]:
    templates = _load()
    now = datetime.now(timezone.utc).isoformat()
    template = {
        "id": f"tpl_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}",
        "name": name,
        "domain": domain,
        "description": description or f"{name} criteria for {domain} domain",
        "criteria": criteria,
        "created_at": now,
        "updated_at": now,
    }
    templates.append(template)
    _save(templates)
    return template


def get_template(template_id: str) -> dict[str, Any] | None:
    for t in _load():
        if t["id"] == template_id:
            return t
    return None


def list_templates(domain: str | None = None) -> list[dict[str, Any]]:
    templates = _load()
    if domain:
        templates = [t for t in templates if t["domain"] == domain]
    templates.sort(key=lambda t: t.get("created_at", ""), reverse=True)
    return templates


def update_template(
    template_id: str,
    name: str | None = None,
    domain: str | None = None,
    criteria: list[dict[str, Any]] | None = None,
    description: str | None = None,
) -> dict[str, Any] | None:
    templates = _load()
    for i, t in enumerate(templates):
        if t["id"] == template_id:
            if name:
                t["name"] = name
            if domain:
                t["domain"] = domain
            if criteria is not None:
                t["criteria"] = criteria
            if description is not None:
                t["description"] = description
            t["updated_at"] = datetime.now(timezone.utc).isoformat()
            templates[i] = t
            _save(templates)
            return t
    return None


def delete_template(template_id: str) -> bool:
    templates = _load()
    for i, t in enumerate(templates):
        if t["id"] == template_id:
            templates.pop(i)
            _save(templates)
            return True
    return False
