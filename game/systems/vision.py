"""Niebla: radio VISION_RADIUS alrededor del jugador (euclideo, sin raycast).

- visible(cell) -> bool, usado por tiles/enemigos/objetos para no dibujar fuera.
- draw_fog: borde tramado (pyxel.dither 0.5) en el anillo exterior; fuera, nada (fondo color 1).
- Platalinterna activa: game/ui/minimap.py dibuja el mapa entero 2 s (o recorte: radio VISION_RADIUS_FLASH).
"""
from __future__ import annotations


class Vision:
    def __init__(self, radius: int):
        raise NotImplementedError

    def set_center(self, cell: tuple[int, int]) -> None:
        raise NotImplementedError

    def visible(self, cell: tuple[int, int]) -> bool:
        raise NotImplementedError

    def draw_fog(self, camera) -> None:
        raise NotImplementedError
