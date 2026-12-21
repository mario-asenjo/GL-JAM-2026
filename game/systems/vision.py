"""Niebla: radio VISION_RADIUS alrededor del jugador (euclideo, sin raycast).

- visible(cell) -> bool, usado por tiles/enemigos/objetos para no dibujar fuera.
- draw_fog: borde tramado (pyxel.dither 0.5) en el anillo exterior; fuera, nada (fondo color 1).
- Platalinterna activa: game/ui/minimap.py dibuja el mapa entero 2 s (o recorte: radio VISION_RADIUS_FLASH).
"""
from __future__ import annotations

import pyxel

from game import config as C

T = C.TILE


class Vision:
    def __init__(self, radius: int):
        self.radius = radius
        self.cx = self.cy = 0.0

    def set_center(self, cell: tuple[float, float]) -> None:
        """Centro en celdas; admite decimales para que la niebla siga al jugador suavemente."""
        self.cx, self.cy = cell[0] + 0.5, cell[1] + 0.5

    def _d2(self, x: float, y: float) -> float:
        return (x + 0.5 - self.cx) ** 2 + (y + 0.5 - self.cy) ** 2

    def visible(self, cell: tuple[float, float]) -> bool:
        return self._d2(*cell) <= self.radius ** 2

    def draw_fog(self, camera, bg: int = 1) -> None:
        r = self.radius
        bx, by = int(self.cx), int(self.cy)
        for y in range(by - r - 1, by + r + 2):
            for x in range(bx - r - 1, bx + r + 2):
                d2 = self._d2(x, y)
                if d2 > r * r:
                    continue
                if d2 > (r - 1.2) ** 2:
                    pyxel.dither(0.6)
                elif d2 > (r - 2.6) ** 2:
                    pyxel.dither(0.25)
                else:
                    continue
                pyxel.rect(x * T, y * T, T, T, bg)
        pyxel.dither(1.0)
