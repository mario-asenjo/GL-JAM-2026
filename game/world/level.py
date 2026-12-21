"""Estado de un nivel: rejilla, objetos en el suelo, salidas, decorados, y si esta limpio.

    level = Level(cfg, seed)
    level.is_wall(x, y) / level.is_free(x, y)
    level.start              # celda central del jugador
    level.spawns             # esquinas para fantasmas
    level.pickups            # {(x, y): kind}   kind: "ak"|"glock"|"bat"|"ammo"|fruta
    level.exits              # [] hasta open_exits(); luego 2 celdas del borde
    level.exit_anim          # 0..1 animacion de apertura (exit_open0..2 -> exit)
    level.gates_closed       # nivel 3 tras FINAL_TRIGGER
"""
from __future__ import annotations


class Level:
    def __init__(self, cfg, seed: int | None = None):
        raise NotImplementedError

    def is_wall(self, x: int, y: int) -> bool:
        raise NotImplementedError

    def is_free(self, x: int, y: int) -> bool:
        raise NotImplementedError

    def take_pickup(self, x: int, y: int) -> str | None:
        raise NotImplementedError

    def open_exits(self, rng) -> None:
        """Elige EXITS_PER_LEVEL salidas al azar entre border_exit_candidates y las abre."""
        raise NotImplementedError

    def close_gates(self) -> None:
        raise NotImplementedError

    def update(self) -> None:
        """Avanza animaciones (apertura de salidas)."""
        raise NotImplementedError
