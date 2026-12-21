"""Laberinto (game/world/maze.py)."""
import time
from collections import deque

import pytest

from game.world import maze


def _floors(g):
    return {(x, y) for y, r in enumerate(g) for x, v in enumerate(r) if v == 0}


@pytest.mark.parametrize("size", [25, 31, 35])
def test_shape_border_and_connectivity(size):
    g = maze.generate(size, seed=1)
    assert len(g) == size and all(len(r) == size for r in g)
    assert all(g[0][i] == g[-1][i] == g[i][0] == g[i][-1] == 1 for i in range(size))
    fl = _floors(g)
    start = next(iter(fl))
    seen, q = {start}, deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c = (x + dx, y + dy)
            if c in fl and c not in seen:
                seen.add(c)
                q.append(c)
    assert seen == fl


def test_deterministic_and_has_loops():
    a, b = maze.generate(31, seed=7), maze.generate(31, seed=7)
    assert a == b
    fl = _floors(a)
    edges = sum(1 for (x, y) in fl for c in ((x + 1, y), (x, y + 1)) if c in fl)
    assert edges > len(fl) - 1, "sin bucles: un arbol perfecto encierra al jugador"


def test_fast():
    t = time.perf_counter()
    maze.generate(35, seed=3)
    assert time.perf_counter() - t < 0.05


def test_corners_and_exits():
    g = maze.generate(25, seed=2)
    cs = maze.corners(g)
    assert len(cs) == 4 and all(g[y][x] == 0 for x, y in cs)
    ex = maze.border_exit_candidates(g)
    assert len(ex) >= 2
    for x, y in ex:
        assert x in (0, 24) or y in (0, 24)
        assert (x, y) not in {(0, 0), (0, 24), (24, 0), (24, 24)}
