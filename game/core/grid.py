"""Utilidades de rejilla puras (sin pyxel): direcciones, distancias y BFS."""
from __future__ import annotations

from collections.abc import Callable

Cell = tuple[int, int]
DIRS: list[Cell] = [(1, 0), (-1, 0), (0, -1), (0, 1)]


def dist(a: Cell, b: Cell) -> float:
    """Distancia euclidea en celdas."""
    raise NotImplementedError


def bfs(start: Cell, is_free: Callable[[int, int], bool], w: int, h: int) -> dict[Cell, int]:
    """Distancias en pasos desde start a todas las celdas alcanzables."""
    raise NotImplementedError


def next_step(start: Cell, goal: Cell, is_free: Callable[[int, int], bool], w: int, h: int) -> Cell | None:
    """Primera celda del camino mas corto de start a goal (None si no hay camino)."""
    raise NotImplementedError


def line_cells(start: Cell, d: Cell, max_len: int, is_free: Callable[[int, int], bool]) -> list[Cell]:
    """Celdas libres en linea recta desde start (sin incluirla) hasta max_len o el primer muro."""
    raise NotImplementedError
