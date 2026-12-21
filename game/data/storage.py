"""Ajustes y highscores en JSON en pyxel.user_data_dir(SAVE_VENDOR, SAVE_APP) (en web usa localStorage).
Las funciones aceptan `folder` para los tests (tests/test_storage.py). Fichero corrupto o ausente -> valores por defecto.

    settings.json   = DEFAULT_SETTINGS + cambios
    highscores.json = [{"name": str, "score": int, "level": int, "date": "YYYY-MM-DD"}], ordenado desc,
                      maximo HIGHSCORE_SLOTS
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from game import config as C


# shortcut: la ruta que usa pyxel.user_data_dir en escritorio, para leer la escala ANTES de pyxel.init;
# si pyxel cambia esa ruta, la escala vuelve a la de por defecto (el resto de ajustes no se ve afectado).
PRE_INIT_DIR = Path.home() / ".pyxel" / C.SAVE_VENDOR.lower() / C.SAVE_APP.lower()


def data_dir() -> Path:
    import pyxel  # solo aqui: el resto del modulo se testea sin pyxel
    return Path(pyxel.user_data_dir(C.SAVE_VENDOR, C.SAVE_APP))


def _read(path: Path, default):
    try:
        v = json.loads(path.read_text(encoding="utf-8"))
        return v if isinstance(v, type(default)) else default
    except (OSError, ValueError):
        return default


def _write(path: Path, data) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(path)  # escritura atomica: un cierre a medias no corrompe el fichero
    except OSError:
        pass


def load_settings(folder: Path | None = None) -> dict:
    s = _read((folder or data_dir()) / "settings.json", {})
    return {k: s.get(k, v) if type(s.get(k, v)) is type(v) or isinstance(v, float) and isinstance(s.get(k), int)
            else v for k, v in C.DEFAULT_SETTINGS.items()}


def save_settings(settings: dict, folder: Path | None = None) -> None:
    _write((folder or data_dir()) / "settings.json", settings)


def load_highscores(folder: Path | None = None) -> list[dict]:
    hs = _read((folder or data_dir()) / "highscores.json", [])
    hs = [h for h in hs if isinstance(h, dict) and isinstance(h.get("score"), int) and isinstance(h.get("name"), str)]
    return sorted(hs, key=lambda h: -h["score"])[:C.HIGHSCORE_SLOTS]


def qualifies(score: int, scores: list[dict]) -> bool:
    """True si entra en el top HIGHSCORE_SLOTS."""
    return len(scores) < C.HIGHSCORE_SLOTS or score > scores[-1]["score"]


def add_highscore(name: str, score: int, level: int, folder: Path | None = None) -> list[dict]:
    hs = load_highscores(folder)
    hs.append({"name": name, "score": score, "level": level, "date": date.today().isoformat()})
    hs = sorted(hs, key=lambda h: -h["score"])[:C.HIGHSCORE_SLOTS]  # sort estable: empate -> el antiguo primero
    _write((folder or data_dir()) / "highscores.json", hs)
    return hs
