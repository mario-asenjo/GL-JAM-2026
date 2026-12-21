"""Dibuja las celdas visibles del nivel con los tiles de su tema (lvlN_*).

- Muro con suelo debajo -> lvlN_wall_front; si no, lvlN_wall.
- Suelo: lvlN_floor0..2 elegido por hash de (x, y) (estable), decorado lvlN_deco* en ~4 % de suelos.
- Salidas: exit_hint (oculta), exit_open0..2 (animando), exit (abierta), gate (cerrada).
- Solo dibuja celdas con dist <= radio (ver systems/vision.py). Fondo fuera de la vision: color 1.
Se dibuja en coordenadas de mundo: PlayScene ya ha puesto pyxel.camera.
"""
from __future__ import annotations

from game import config as C
from game.assets import sprites

T = C.TILE


def _h(x: int, y: int) -> int:
    return (x * 73856093) ^ (y * 19349663)


def draw_level(assets, level, camera, visible) -> None:
    n, th = level.size, level.cfg.n
    x0, y0 = max(0, int(camera.x // T)), max(0, int(camera.y // T))
    x1, y1 = min(n, int((camera.x + C.SCREEN_W) // T) + 2), min(n, int((camera.y + C.SCREEN_H) // T) + 2)
    exits, hints = set(level.exits), set(level.hints)
    for y in range(y0, y1):
        for x in range(x0, x1):
            if not visible((x, y)):
                continue
            sx, sy = x * T, y * T
            if (x, y) in exits:
                if level.gates_closed:
                    kind = "gate"
                elif level.exit_anim < 1:
                    kind = f"exit_open{min(2, int(level.exit_anim * 3))}"
                else:
                    kind = "exit"
                assets.blt(sx, sy, sprites.tile(th, kind), colkey=None)
            elif level.grid[y][x]:
                below = y + 1 < n and level.grid[y + 1][x] == 0
                kind = "exit_hint" if (x, y) in hints else "wall_front" if below else "wall"
                assets.blt(sx, sy, sprites.tile(th, kind), colkey=None)
            else:
                h = _h(x, y)
                assets.blt(sx, sy, sprites.tile(th, f"floor{h % 3}"), colkey=None)
                if h % 97 < 4:
                    assets.blt(sx, sy, sprites.tile(th, f"deco{h // 97 % 3}"))
