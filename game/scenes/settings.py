"""Ajustes: Volumen musica, Volumen efectos, Pantalla completa (si/no), Brillo, Filtro (nitido/suave/retro),
Escala x1-x4 ("al reiniciar"), Musica (original/CC0, al reiniciar), Volver. Cada cambio se aplica
(app.apply_settings) y se guarda (storage.save_settings). Se abre con push desde menu o pausa; ESC = pop."""
from __future__ import annotations

from game.core.scene import Scene


class SettingsScene(Scene):
    draws_below = True

    def __init__(self, app):
        super().__init__(app)
        raise NotImplementedError
