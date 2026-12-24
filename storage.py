# SPDX-License-Identifier: GPL-3.0-or-later
# -*- coding: utf-8 -*-
"""Persistance locale JSON pour Todo96 : validation et écriture atomique."""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any

APP_NAME = "Todo96"
DATA_FILENAME = "todolist_data.json"


def default_data() -> dict[str, list[dict[str, Any]]]:
    """Retourne un jeu de données initial propre (copie neuve à chaque appel)."""
    return {
        "categories": [
            {
                "name": "Général",
                "tasks": [
                    {"text": "Bienvenue dans Todo96 !", "done": False},
                    {"text": "Clique sur une tâche pour modifier son texte", "done": False},
                    {
                        "text": "Glisse une tâche (⋮⋮) pour la réordonner ou changer de catégorie",
                        "done": True,
                    },
                ],
            },
            {
                "name": "Courses",
                "tasks": [
                    {"text": "Pain, lait, café", "done": False},
                ],
            },
            {"name": "Travail", "tasks": []},
        ]
    }


def _dir_is_writable(directory: Path) -> bool:
    """Vérifie qu'on peut créer et renommer un fichier dans `directory` sans polluer."""
    try:
        directory.mkdir(parents=True, exist_ok=True)
        fd, probe = tempfile.mkstemp(prefix=".todo96_probe_", dir=str(directory))
        os.close(fd)
        os.unlink(probe)
        return True
    except OSError:
        return False


def resolve_data_path(
    *,
    frozen: bool | None = None,
    executable: str | None = None,
    module_file: str | None = None,
) -> Path:
    """Résout le chemin de `todolist_data.json` (portable si dossier inscriptible, sinon profil utilisateur)."""
    is_frozen = getattr(sys, "frozen", False) if frozen is None else frozen
    if is_frozen:
        base = Path(executable or sys.executable).resolve().parent
    else:
        base = Path(module_file or __file__).resolve().parent

    if _dir_is_writable(base):
        return base / DATA_FILENAME

    if sys.platform.startswith("win"):
        fallback_root = Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming")
    else:
        fallback_root = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    fallback_dir = fallback_root / APP_NAME
    fallback_dir.mkdir(parents=True, exist_ok=True)
    return fallback_dir / DATA_FILENAME


def sanitize_data(raw: Any) -> dict[str, list[dict[str, Any]]] | None:
    """Valide et normalise la structure JSON ; retourne None si la racine est invalide."""
    if not isinstance(raw, dict) or not isinstance(raw.get("categories"), list):
        return None

    categories: list[dict[str, Any]] = []
    for raw_cat in raw["categories"]:
        if not isinstance(raw_cat, dict):
            continue
        name = str(raw_cat.get("name", "")).strip()
        if not name:
            continue
        raw_tasks = raw_cat.get("tasks", [])
        tasks: list[dict[str, Any]] = []
        if isinstance(raw_tasks, list):
            for raw_task in raw_tasks:
                if not isinstance(raw_task, dict):
                    continue
                text = " ".join(str(raw_task.get("text", "")).splitlines()).strip()
                if not text:
                    continue
                tasks.append({"text": text, "done": bool(raw_task.get("done", False))})
        categories.append({"name": name, "tasks": tasks})

    result: dict[str, Any] = {"categories": categories}
    theme_pref = raw.get("theme")
    if theme_pref in ("light", "dark"):
        result["theme"] = theme_pref
    return result


def load_data(path: Path | str) -> dict[str, list[dict[str, Any]]]:
    """Charge et assainit le fichier JSON ; retombe sur `default_data()` s'il est absent ou corrompu."""
    file_path = Path(path)
    try:
        with file_path.open("r", encoding="utf-8") as handle:
            raw = json.load(handle)
    except (OSError, ValueError):
        return default_data()

    cleaned = sanitize_data(raw)
    return cleaned if cleaned is not None else default_data()


def save_data(data: dict[str, Any], path: Path | str) -> bool:
    """Sauvegarde atomiquement `data` en UTF-8 JSON (fichier temporaire + os.replace)."""
    file_path = Path(path)
    tmp_path: str | None = None
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        fd, tmp_path = tempfile.mkstemp(
            prefix=f".{file_path.name}.",
            suffix=".tmp",
            dir=str(file_path.parent),
        )
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, str(file_path))
        return True
    except OSError:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
        return False
