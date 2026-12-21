"""Pausa (ESC en juego), superpuesta con la partida oscurecida (dither) debajo: Continuar / Ajustes / Salir.
Salir -> TitleScene SIN guardar highscore. ESC = Continuar. El cronometro no corre."""
from __future__ import annotations

import pyxel

from game import config as C
from game.core import input as I
from game.core.scene import Scene
from game.ui.widgets import Item, Menu, big_text, draw_frame

W, H = C.SCREEN_W, C.SCREEN_H


def dim_screen(amount: float = 0.6) -> None:
    pyxel.dither(amount)
    pyxel.rect(0, 0, W, H, 1)
    pyxel.dither(1.0)


class PauseScene(Scene):
    draws_below = True

    def __init__(self, app):
        super().__init__(app)
        from game.scenes.settings import SettingsScene
        from game.scenes.title import TitleScene
        sc = app.scenes
        self.menu = Menu([
            Item("Continuar", sc.pop),
            Item("Ajustes", lambda: sc.push(SettingsScene(app))),
            Item("Salir al menú", lambda: sc.goto(TitleScene(app))),
        ])

    def enter(self) -> None:
        pyxel.mouse(True)

    def exit(self) -> None:
        pyxel.mouse(False)

    def update(self) -> None:
        if I.pressed(I.BACK):
            self.app.assets.sfx("menu_back")
            self.app.scenes.pop()
            return
        self.menu.update(self.app.assets)

    def draw(self) -> None:
        a = self.app.assets
        dim_screen()
        draw_frame(a, W // 2 - 110, 110, 220, 150)
        big_text(a, W // 2, 120, "PAUSA", 12)
        self.menu.draw(a, W // 2, 160)
        hint = "Salir no guarda la puntuación"
        a.text((W - a.text_width(hint)) // 2, 236, hint, 10)
