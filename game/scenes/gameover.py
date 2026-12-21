"""Game Over: jingle game_over, "GAME OVER", desglose de puntos y caja de nombre (widgets.TextInput).
Enter guarda (storage.add_highscore, sonido highscore) -> HighscoresScene(highlight=posicion).
ESC -> TitleScene sin guardar. Si la puntuacion no entra en el top, solo "pulsa Enter"."""
from __future__ import annotations

from game.core.scene import Scene


class GameOverScene(Scene):
    def __init__(self, app, score):
        super().__init__(app)
        raise NotImplementedError
