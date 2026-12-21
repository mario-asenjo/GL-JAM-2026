"""Nombres de sprites del atlas (ver ASSETS.md). Funciones puras: sin pyxel, faciles de testear."""
from __future__ import annotations

DIR_NAMES = {(1, 0): "r", (-1, 0): "l", (0, -1): "u", (0, 1): "d"}
GHOST_COLORS = ["red", "pink", "cyan", "orange", "lime", "purple", "blue", "bone"]


def dir_name(d: tuple[int, int]) -> str:
    return DIR_NAMES[d]


def player(direction: tuple[int, int], frame: int, weapon: str | None = None, shield: bool = False) -> str:
    """player[_ak|_glock|_bat][_blue]_{r,l,u,d}{0..2}"""
    w = f"_{weapon}" if weapon else ""
    b = "_blue" if shield else ""
    return f"player{w}{b}_{dir_name(direction)}{frame % 3}"


def ghost(color: str, direction: tuple[int, int], frame: int) -> str:
    return f"ghost_{color}_{dir_name(direction)}{frame % 2}"


def tile(level: int, kind: str) -> str:
    """kind: floor0..2, wall, wall_front, deco0..2, exit_hint, exit_open0..2, exit, gate"""
    return f"lvl{level}_{kind}"


FRUITS = {"platalinterna": "fruit_platalinterna", "framvida": "fruit_framvida", "nuezcoraza": "fruit_nuezcoraza"}
WEAPONS = {"ak": "weapon_ak", "glock": "weapon_glock", "bat": "weapon_bat"}
