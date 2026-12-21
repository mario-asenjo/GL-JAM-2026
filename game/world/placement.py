"""Reparto aleatorio de objetos (puro, sin pyxel):
- arma del nivel en una celda con distancia BFS >= 50 % de la maxima desde el inicio;
- cfg.ammo_packs packs de municion y 1 de cada fruta de cfg.fruits, en suelos libres;
- nada en la celda de inicio, en las esquinas de aparicion ni dos cosas en la misma celda.
"""
from __future__ import annotations


def place_pickups(grid, cfg, start, spawns, rng) -> dict[tuple[int, int], str]:
    raise NotImplementedError
