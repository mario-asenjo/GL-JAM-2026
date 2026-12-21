"""Hall of fame centrado: top 10 (puesto, nombre, puntos, nivel). ESC o Enter vuelve al menu."""
from __future__ import annotations

from game.core.scene import Scene


class HighscoresScene(Scene):
    def __init__(self, app, highlight: int | None = None):
        super().__init__(app)
        raise NotImplementedError
