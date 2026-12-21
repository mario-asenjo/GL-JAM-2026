"""Generador de laberintos (puro, sin pyxel). Referencia: tools/mockup.py::maze.

Reglas (tests/test_maze.py):
- size impar (25, 31, 35); grid[y][x] == 1 muro, 0 suelo; borde exterior siempre muro.
- DFS iterativo (recursive backtracker) desde (1,1) + quitar ~ratio*size*size muros que separen
  dos suelos en linea (crea bucles). Todo el suelo conectado.
- Deterministico con seed. 35x35 en < 50 ms.
"""
from __future__ import annotations

Grid = list[list[int]]


def generate(size: int, seed: int | None = None, loop_ratio: float = 0.10) -> Grid:
    raise NotImplementedError


def corners(grid: Grid) -> list[tuple[int, int]]:
    """Las 4 celdas de suelo mas cercanas a cada esquina (aparicion de fantasmas)."""
    raise NotImplementedError


def border_exit_candidates(grid: Grid) -> list[tuple[int, int]]:
    """Muros del borde (sin esquinas) con suelo justo dentro: posibles salidas."""
    raise NotImplementedError
