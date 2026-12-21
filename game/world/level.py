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

import random

from game import config as C
from game.world import maze
from game.world.placement import place_pickups

EXIT_ANIM_SEC = 0.6


class Level:
    def __init__(self, cfg, seed: int | None = None):
        self.cfg = cfg
        self.rng = random.Random(seed)
        self.grid = maze.generate(cfg.size, seed, C.MAZE_LOOP_RATIO)
        self.size = n = cfg.size
        c = n // 2 | 1  # celda impar: siempre suelo en el DFS
        self.start = (c, c)
        self.spawns = maze.corners(self.grid)
        self.pickups = place_pickups(self.grid, cfg, self.start, self.spawns, self.rng)
        # las salidas se eligen ya para poder insinuarlas (exit_hint) antes de abrirlas
        self.hints = self.rng.sample(maze.border_exit_candidates(self.grid), C.EXITS_PER_LEVEL)
        self.exits: list[tuple[int, int]] = []
        self.exit_anim = 0.0
        self.gates_closed = False

    def is_wall(self, x: int, y: int) -> bool:
        if not (0 <= x < self.size and 0 <= y < self.size):
            return True
        return self.grid[y][x] == 1 and (x, y) not in self.exits

    def is_free(self, x: int, y: int) -> bool:
        return not self.is_wall(x, y) and not (self.gates_closed and (x, y) in self.exits)

    def take_pickup(self, x: int, y: int) -> str | None:
        return self.pickups.pop((x, y), None)

    def open_exits(self, rng=None) -> None:
        """Abre las EXITS_PER_LEVEL salidas (elegidas al azar entre border_exit_candidates al crear el nivel)."""
        self.exits = list(self.hints)

    def close_gates(self) -> None:
        self.gates_closed = True

    def update(self) -> None:
        """Avanza animaciones (apertura de salidas)."""
        if self.exits and self.exit_anim < 1:
            self.exit_anim = min(1.0, self.exit_anim + 1 / (EXIT_ANIM_SEC * C.FPS))
