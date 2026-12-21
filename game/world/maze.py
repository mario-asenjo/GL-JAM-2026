"""Generador de laberintos (puro, sin pyxel). Referencia: tools/mockup.py::maze.

Reglas (tests/test_maze.py):
- size impar (25, 31, 35); grid[y][x] == 1 muro, 0 suelo; borde exterior siempre muro.
- DFS iterativo (recursive backtracker) desde (1,1) + quitar ~ratio*size*size muros que separen
  dos suelos en linea (crea bucles). Todo el suelo conectado.
- Deterministico con seed. 35x35 en < 50 ms.
"""
from __future__ import annotations

import random

Grid = list[list[int]]


def generate(size: int, seed: int | None = None, loop_ratio: float = 0.10) -> Grid:
    r = random.Random(seed)
    n = size
    g = [[1] * n for _ in range(n)]
    g[1][1] = 0
    st = [(1, 1)]
    while st:
        x, y = st[-1]
        nb = [(dx, dy) for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2))
              if 0 < x + dx < n - 1 and 0 < y + dy < n - 1 and g[y + dy][x + dx]]
        if not nb:
            st.pop()
            continue
        dx, dy = r.choice(nb)
        g[y + dy // 2][x + dx // 2] = 0
        g[y + dy][x + dx] = 0
        st.append((x + dx, y + dy))
    walls = [(x, y) for y in range(1, n - 1) for x in range(1, n - 1)
             if g[y][x] and ((g[y][x - 1] == 0 == g[y][x + 1]) or (g[y - 1][x] == 0 == g[y + 1][x]))]
    for x, y in r.sample(walls, min(len(walls), int(loop_ratio * n * n))):
        g[y][x] = 0
    return g


def corners(grid: Grid) -> list[tuple[int, int]]:
    """Las 4 celdas de suelo mas cercanas a cada esquina (aparicion de fantasmas)."""
    n = len(grid)
    floors = [(x, y) for y in range(n) for x in range(n) if grid[y][x] == 0]
    out = []
    for cx, cy in ((1, 1), (n - 2, 1), (1, n - 2), (n - 2, n - 2)):
        out.append(min(floors, key=lambda c: (c[0] - cx) ** 2 + (c[1] - cy) ** 2))
    return out


def border_exit_candidates(grid: Grid) -> list[tuple[int, int]]:
    """Muros del borde (sin esquinas) con suelo justo dentro: posibles salidas."""
    n = len(grid)
    out = []
    for i in range(1, n - 1):
        for (x, y), (ix, iy) in (((i, 0), (i, 1)), ((i, n - 1), (i, n - 2)),
                                 ((0, i), (1, i)), ((n - 1, i), (n - 2, i))):
            if grid[iy][ix] == 0:
                out.append((x, y))
    return out
