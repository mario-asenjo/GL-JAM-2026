"""Hall of fame centrado: top 10 (puesto, nombre, puntos, nivel). ESC o Enter vuelve al menu."""
from __future__ import annotations

import pyxel

from game import config as C
from game.core import input as I
from game.core.scene import Scene
from game.data import storage
from game.ui.widgets import big_text, draw_frame

W, H = C.SCREEN_W, C.SCREEN_H


class HighscoresScene(Scene):
    def __init__(self, app, highlight: int | None = None):
        super().__init__(app)
        self.highlight = highlight
        self.scores = storage.load_highscores()
        self.t = 0

    def enter(self) -> None:
        pyxel.mouse(True)
        if self.app.assets.current_music not in ("menu", "game_over"):
            self.app.assets.play_music("menu")

    def update(self) -> None:
        self.t += 1
        if self.t > 5 and (I.pressed(I.BACK) or I.pressed(I.ACCEPT) or I.clicked()):
            from game.scenes.title import TitleScene
            self.app.assets.sfx("menu_back")
            self.app.scenes.goto(TitleScene(self.app))

    def draw(self) -> None:
        from game.scenes.title import draw_backdrop
        a = self.app.assets
        draw_backdrop(a, self.t, 2)
        draw_frame(a, W // 2 - 150, 30, 300, 316)
        big_text(a, W // 2, 40, "HALL OF FAME", 12)
        cols = (W // 2 - 126, W // 2 - 96, W // 2 + 20, W // 2 + 96)
        for x, h in zip(cols, ("#", "NOMBRE", "PUNTOS", "NIVEL")):
            a.text(x, 78, h, 27)
        if not self.scores:
            s = "Todavía nadie ha escapado... ni lo intentó."
            a.text((W - a.text_width(s)) // 2, 170, s, 9)
        for i, h in enumerate(self.scores):
            y = 96 + i * 22
            hl = i == self.highlight
            col = (12 if self.t // 6 % 2 else 19) if hl else (9 if i else 13)
            if hl:
                pyxel.rect(W // 2 - 132, y - 3, 264, 18, 4)
            for x, v in zip(cols, (f"{i + 1}.", h["name"], f"{h['score']:05d}", str(h.get("level", "")))):
                a.text(x, y, v, col, big=True)
        s = "Enter / ESC para volver"
        a.text((W - a.text_width(s)) // 2, 326, s, 10)
