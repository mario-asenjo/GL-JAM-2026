"""Game Over: jingle game_over, "GAME OVER", desglose de puntos y caja de nombre (widgets.TextInput).
Enter guarda (storage.add_highscore, sonido highscore) -> HighscoresScene(highlight=posicion).
ESC -> TitleScene sin guardar. Si la puntuacion no entra en el top, solo "pulsa Enter"."""
from __future__ import annotations

import pyxel

from game import config as C
from game.core import input as I
from game.core.scene import Scene
from game.data import storage
from game.systems.scoring import level_score, time_multiplier
from game.ui.hud import fmt_time
from game.ui.widgets import TextInput, big_text, draw_frame

W, H = C.SCREEN_W, C.SCREEN_H


class GameOverScene(Scene):
    def __init__(self, app, score):
        super().__init__(app)
        self.score = score
        self.total = score.total()
        self.level = score.levels[-1].level if score.levels else 1
        self.qualifies = storage.qualifies(self.total, storage.load_highscores())
        self.input = TextInput(C.NAME_MIN, C.NAME_MAX)
        self.t = 0

    def enter(self) -> None:
        a = self.app.assets
        a.current_music = None
        a.play_music("game_over")

    def update(self) -> None:
        from game.scenes.highscores import HighscoresScene
        from game.scenes.title import TitleScene
        a, sc = self.app.assets, self.app.scenes
        self.t += 1
        if I.pressed(I.BACK):
            a.sfx("menu_back")
            sc.goto(TitleScene(self.app))
            return
        if self.qualifies:
            self.input.update(a)
        if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_KP_ENTER):
            if not self.qualifies:
                sc.goto(HighscoresScene(self.app))
            elif self.input.valid:
                hs = storage.add_highscore(self.input.text, self.total, self.level)
                a.sfx("highscore")
                pos = next((i for i, h in enumerate(hs) if h["name"] == self.input.text and h["score"] == self.total), None)
                sc.goto(HighscoresScene(self.app, highlight=pos))
            else:
                a.sfx("shoot_empty")

    def draw(self) -> None:
        a = self.app.assets
        pyxel.cls(1)
        for i in range(0, H, 4):  # barras de sangre que bajan
            pyxel.line(0, i, W, i, 2 if (i + self.t // 2) % 16 else 18)
        a.blt(W // 2 - 32, 10, f"boss{(self.t // 12) % 2}", scale=1.0)
        big_text(a, W // 2, 80, "GAME OVER", 30, scale=3)
        draw_frame(a, W // 2 - 170, 124, 340, 236)
        y = 136
        for st in self.score.levels:
            line = (f"Nivel {st.level}: {st.kills} fantasmas · {fmt_time(st.seconds)} "
                    f"· x{time_multiplier(st.seconds)} = {level_score(st)}")
            a.text(W // 2 - 156, y, line, 9)
            y += 14
        if self.score.reached_boss:
            a.text(W // 2 - 156, y, f"Has llegado hasta papá: +{C.POINTS_REACH_BOSS}", 12)
            y += 14
        taken = self.score.hits_taken()
        if taken:
            a.text(W // 2 - 156, y, f"Golpes recibidos: {taken} x {C.POINTS_HIT_TAKEN}", 30)
            y += 14
        a.text(W // 2 - 156, y + 4, f"TOTAL: {self.total}", 12, big=True)
        if self.qualifies:
            s = "¡Nuevo récord! Escribe tu nombre:"
            a.text((W - a.text_width(s)) // 2, 270, s, 8)
            self.input.draw(a, W // 2, 288)
            s = "Enter guardar · ESC salir sin guardar"
        else:
            s = "Pulsa Enter para ver el hall of fame"
        a.text((W - a.text_width(s)) // 2, 336, s, 10)
