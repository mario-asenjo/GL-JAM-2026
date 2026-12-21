"""Ajustes y highscores en JSON en pyxel.user_data_dir(SAVE_VENDOR, SAVE_APP) (en web usa localStorage).
Las funciones aceptan `folder` para los tests (tests/test_storage.py). Fichero corrupto o ausente -> valores por defecto.

    settings.json   = DEFAULT_SETTINGS + cambios
    highscores.json = [{"name": str, "score": int, "level": int, "date": "YYYY-MM-DD"}], ordenado desc,
                      maximo HIGHSCORE_SLOTS
"""
from __future__ import annotations

from pathlib import Path


def data_dir() -> Path:
    raise NotImplementedError


def load_settings(folder: Path | None = None) -> dict:
    raise NotImplementedError


def save_settings(settings: dict, folder: Path | None = None) -> None:
    raise NotImplementedError


def load_highscores(folder: Path | None = None) -> list[dict]:
    raise NotImplementedError


def qualifies(score: int, scores: list[dict]) -> bool:
    """True si entra en el top HIGHSCORE_SLOTS."""
    raise NotImplementedError


def add_highscore(name: str, score: int, level: int, folder: Path | None = None) -> list[dict]:
    raise NotImplementedError
