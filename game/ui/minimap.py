"""Minimapa de la Platalinterna: el nivel entero a MINIMAP_CELL px por celda, centrado, durante 2 s.
Muros color 21, suelo 1, salidas 7, objetos 12, fantasmas 30, jugador 9 (parpadeando)."""
from __future__ import annotations

import pyxel

from game import config as C


def draw_minimap(level, player, enemies) -> None:
    m, n = C.MINIMAP_CELL, level.size
    ox, oy = (C.SCREEN_W - n * m) // 2, (C.SCREEN_H - n * m) // 2
    pyxel.rect(ox - 4, oy - 4, n * m + 8, n * m + 8, 1)
    pyxel.rectb(ox - 4, oy - 4, n * m + 8, n * m + 8, 12)
    for y in range(n):
        for x in range(n):
            if level.grid[y][x]:
                pyxel.rect(ox + x * m, oy + y * m, m, m, 21)
    for x, y in level.exits:
        pyxel.rect(ox + x * m, oy + y * m, m, m, 7)
    for x, y in level.pickups:
        pyxel.rect(ox + x * m + 2, oy + y * m + 2, m - 4, m - 4, 12)
    for g in enemies.alive:
        pyxel.circ(ox + g.pos[0] / C.TILE * m + m / 2, oy + g.pos[1] / C.TILE * m + m / 2, m // 2 - 1, 30)
    if (pyxel.frame_count // 4) % 2:
        pyxel.circ(ox + player.pos[0] / C.TILE * m + m / 2, oy + player.pos[1] / C.TILE * m + m / 2, m // 2, 9)
