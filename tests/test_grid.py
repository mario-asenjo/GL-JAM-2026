"""Utilidades de rejilla (game/core/grid.py)."""
from game.core import grid

G = [
    "#####",
    "#..##",
    "#.#.#",
    "#...#",
    "#####",
]


def free(x, y):
    return G[y][x] == "."


def test_bfs_and_next_step():
    d = grid.bfs((1, 1), free, 5, 5)
    assert d[(1, 1)] == 0 and d[(3, 3)] == 4 and (2, 2) not in d
    assert grid.next_step((1, 1), (3, 3), free, 5, 5) == (1, 2)
    assert grid.next_step((1, 1), (2, 2), free, 5, 5) is None


def test_line_cells_stops_at_wall():
    assert grid.line_cells((1, 3), (1, 0), 4, free) == [(2, 3), (3, 3)]
    assert grid.line_cells((1, 3), (1, 0), 1, free) == [(2, 3)]


def test_dist():
    assert grid.dist((0, 0), (3, 4)) == 5
