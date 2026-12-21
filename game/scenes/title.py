"""Menu principal: logo (escala 2, centrado) + Jugar / Highscores / Ajustes / Salir. Musica "menu".
Jugar -> PlayScene(nivel 1) · Highscores -> HighscoresScene · Ajustes -> push(SettingsScene) · Salir -> app.quit()."""
from __future__ import annotations

import math

import pyxel

from game import config as C
from game.assets import sprites
from game.core.scene import Scene
from game.ui.widgets import Item, Menu

W, H = C.SCREEN_W, C.SCREEN_H


def draw_backdrop(assets, t: int, level: int = 1) -> None:
    """Fondo animado de los menus: suelo del nivel desplazandose y oscurecido con trama."""
    pyxel.cls(1)
    off = (t // 2) % 32
    for y in range(-1, H // C.TILE + 1):
        for x in range(-1, W // C.TILE + 2):
            wall = (x * 7 + y * 3) % 5 == 0 or y % 4 == 0 and x % 6 != 2
            kind = "wall" if wall else f"floor{(x * 7 + y * 13) % 3}"
            assets.blt(x * C.TILE - off // 2, y * C.TILE, sprites.tile(level, kind), colkey=None)
    pyxel.dither(0.75)
    pyxel.rect(0, 0, W, H, 1)
    pyxel.dither(1.0)


def draw_chase(assets, t: int, y: int) -> None:
    """Pac4Dead huyendo de una fila de fantasmas por la parte de abajo (y luego al reves, con la AK)."""
    span = W + 220
    p = (t * 2) % (span * 2)
    back = p >= span
    x = (span - (p - span)) - 110 if back else p - 110
    d = (-1, 0) if back else (1, 0)
    frame = (t // 3) % 3
    assets.blt(x, y, sprites.player(d, frame, "ak" if back else None))
    for i, col in enumerate(sprites.GHOST_COLORS[:4]):
        # ida: los fantasmas persiguen por detras; vuelta: huyen por delante del jugador armado
        gx = x - (i + 2) * 20
        assets.blt(gx, y + round(math.sin((t + i * 7) / 5) * 2), sprites.ghost(col, d, t // 8))


class TitleScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        from game.scenes.highscores import HighscoresScene
        from game.scenes.play import PlayScene
        from game.scenes.settings import SettingsScene
        sc = app.scenes
        self.menu = Menu([
            Item("Jugar", lambda: sc.goto(PlayScene(app))),
            Item("Highscores", lambda: sc.goto(HighscoresScene(app))),
            Item("Ajustes", lambda: sc.push(SettingsScene(app))),
            Item("Salir", app.quit),
        ])
        self.t = 0

    def enter(self) -> None:
        self.app.assets.play_music("menu")
        pyxel.mouse(True)

    def update(self) -> None:
        self.t += 1
        self.menu.update(self.app.assets)

    def draw(self) -> None:
        a = self.app.assets
        draw_backdrop(a, self.t)
        bob = round(math.sin(self.t / 12) * 3)
        a.blt(W // 2 - 104, 70 + bob, "logo", scale=2.0)
        sub = "Un laberinto. Tres armas. Un papá."
        a.text((W - a.text_width(sub)) // 2, 128, sub, 9, border=1)
        self.menu.draw(a, W // 2, 168)
        draw_chase(a, self.t, 290)
        hint = "WASD mover · Enter/clic atacar · E fruta · Q cambiar · ESC pausa"
        a.text((W - a.text_width(hint)) // 2, H - 44, hint, 10, border=1)
        cred = "GlitchLabs Game Jam 2026 · Música CC0: Juhani Junkala"
        if self.app.settings["music_set"] != "cc0":
            cred = "GlitchLabs Game Jam 2026"
        a.text((W - a.text_width(cred)) // 2, H - 22, cred, 10, border=1)
