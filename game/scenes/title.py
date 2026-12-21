"""Menu principal: logo (escala 2, centrado) + Jugar / Highscores / Ajustes / Salir. Musica "menu".
Jugar -> PlayScene(nivel 1) · Highscores -> HighscoresScene · Ajustes -> push(SettingsScene) · Salir -> app.quit()."""
from __future__ import annotations

from game.core.scene import Scene


class TitleScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        raise NotImplementedError
