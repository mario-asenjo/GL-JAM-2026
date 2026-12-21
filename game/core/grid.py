"""Utilidades de rejilla puras (sin pyxel): direcciones, distancias y BFS."""
from __future__ import annotations

from collections import deque
from collections.abc import Callable

Cell = tuple[int, int]
DIRS: list[Cell] = [(1, 0), (-1, 0), (0, -1), (0, 1)]


def dist(a: Cell, b: Cell) -> float:
    """Distancia euclidea en celdas."""
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


def bfs(start: Cell, is_free: Callable[[int, int], bool], w: int, h: int) -> dict[Cell, int]:
    """Distancias en pasos desde start a todas las celdas alcanzables."""
    d = {start: 0}
    q = deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy in DIRS:
            c = (x + dx, y + dy)
            if c not in d and 0 <= c[0] < w and 0 <= c[1] < h and is_free(*c):
                d[c] = d[(x, y)] + 1
                q.append(c)
    return d


def next_step(start: Cell, goal: Cell, is_free: Callable[[int, int], bool], w: int, h: int) -> Cell | None:
    """Primera celda del camino mas corto de start a goal (None si no hay camino)."""
    if start == goal or not is_free(*goal):
        return None
    d = bfs(goal, is_free, w, h)  # desde la meta: el vecino de start con menor distancia
    best = None
    for dx, dy in DIRS:
        c = (start[0] + dx, start[1] + dy)
        if c in d and (best is None or d[c] < d[best]):
            best = c
    return best


def line_cells(start: Cell, d: Cell, max_len: int, is_free: Callable[[int, int], bool]) -> list[Cell]:
    """Celdas libres en linea recta desde start (sin incluirla) hasta max_len o el primer muro."""
    out = []
    x, y = start
    for _ in range(max_len):
        x, y = x + d[0], y + d[1]
        if not is_free(x, y):
            break
        out.append((x, y))
    return out
