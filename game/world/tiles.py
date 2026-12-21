"""Dibuja las celdas visibles del nivel con los tiles de su tema (lvlN_*).

- Muro con suelo debajo -> lvlN_wall_front; si no, lvlN_wall.
- Suelo: lvlN_floor0..2 elegido por hash de (x, y) (estable), decorado lvlN_deco* en ~4 % de suelos.
- Salidas: exit_hint (oculta), exit_open0..2 (animando), exit (abierta), gate (cerrada).
- Solo dibuja celdas con dist <= radio (ver systems/vision.py). Fondo fuera de la vision: color 1.
"""
from __future__ import annotations


def draw_level(assets, level, camera, visible) -> None:
    raise NotImplementedError
