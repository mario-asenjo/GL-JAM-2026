"""Ajustes: Volumen musica, Volumen efectos, Pantalla completa (si/no), Brillo, Filtro (nitido/suave/retro),
Escala x1-x4 ("al reiniciar"), Musica (original/CC0), Temblor, Volver. Cada cambio se aplica
(app.apply_settings) y se guarda (storage.save_settings). Se abre con push desde menu o pausa; ESC = pop."""
from __future__ import annotations

from game import config as C
from game.assets import Assets
from game.core import input as I
from game.core.scene import Scene
from game.ui.widgets import Choice, Item, Menu, Slider, Toggle, big_text, draw_frame

W, H = C.SCREEN_W, C.SCREEN_H


class SettingsScene(Scene):
    draws_below = True

    def __init__(self, app):
        super().__init__(app)
        s = app.settings

        def setter(key):
            def set_(v):
                s[key] = v
                if key == "music_set":
                    self._reload_music()
                app.apply_settings()
                app.save_settings()
            return set_

        def get(key):
            return lambda: s[key]

        self.menu = Menu([
            Slider("Volumen música", get("music_volume"), setter("music_volume"), 0, 1, 0.1),
            Slider("Volumen efectos", get("sfx_volume"), setter("sfx_volume"), 0, 1, 0.1),
            Toggle("Pantalla completa", get("fullscreen"), setter("fullscreen")),
            Slider("Brillo", get("brightness"), setter("brightness"), 0.5, 1.5, 0.1),
            Choice("Filtro", [(0, "Nítido"), (1, "Suave"), (2, "Retro")], get("screen_mode"), setter("screen_mode")),
            Toggle("Temblores", get("shake"), setter("shake")),
            Choice("Escala*", [(k, f"x{k}") for k in (1, 2, 3, 4)], get("display_scale"), setter("display_scale")),
            Choice("Música", [("cc0", "CC0"), ("original", "Original")], get("music_set"), setter("music_set")),
            Item("Volver", self._back),
        ])

    def _reload_music(self) -> None:
        a = self.app.assets
        playing = a.current_music
        a.stop_music()
        self.app.assets = Assets(music_set=self.app.settings["music_set"])
        if playing:
            self.app.assets.play_music(playing)

    def _back(self) -> None:
        self.app.scenes.pop()

    def update(self) -> None:
        if I.pressed(I.BACK):
            self.app.assets.sfx("menu_back")
            self._back()
            return
        self.menu.update(self.app.assets)

    def draw(self) -> None:
        from game.scenes.pause import dim_screen
        a = self.app.assets
        dim_screen(0.75)
        draw_frame(a, W // 2 - 170, 40, 340, 290)
        big_text(a, W // 2, 50, "AJUSTES", 12)
        self.menu.draw(a, W // 2, 86)
        hint = "* al reiniciar el juego · A/D o clic para cambiar"
        a.text((W - a.text_width(hint)) // 2, 306, hint, 10)
