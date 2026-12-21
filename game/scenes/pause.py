"""Pausa (ESC en juego), superpuesta con la partida oscurecida (dither) debajo: Continuar / Ajustes / Salir.
Salir -> TitleScene SIN guardar highscore. ESC = Continuar. El cronometro no corre."""
from __future__ import annotations

from game.core.scene import Scene


class PauseScene(Scene):
    draws_below = True

    def __init__(self, app):
        super().__init__(app)
        raise NotImplementedError
