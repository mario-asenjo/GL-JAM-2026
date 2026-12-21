"""Reparto aleatorio de objetos (puro, sin pyxel):
- arma del nivel en una celda con distancia BFS >= 50 % de la maxima desde el inicio;
- cfg.ammo_packs packs de municion y 1 de cada fruta de cfg.fruits, en suelos libres;
- nada en la celda de inicio, en las esquinas de aparicion ni dos cosas en la misma celda.
"""
from __future__ import annotations

from game.core.grid import bfs


def place_pickups(grid, cfg, start, spawns, rng) -> dict[tuple[int, int], str]:
    n = len(grid)
    d = bfs(start, lambda x, y: grid[y][x] == 0, n, n)
    banned = {start, *spawns}
    out: dict[tuple[int, int], str] = {}
    far = sorted(c for c, k in d.items() if k >= max(d.values()) / 2 and c not in banned)
    out[rng.choice(far)] = cfg.weapon
    free = sorted(c for c in d if c not in banned and c not in out and d[c] > 2)
    rng.shuffle(free)
    for kind in ["ammo"] * cfg.ammo_packs + list(cfg.fruits):
        out[free.pop()] = kind
    return out
