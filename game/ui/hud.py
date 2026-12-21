"""HUD de juego (docs/GDD_ADDENDUM.md §8, ver assets/preview/mockup_*.png).

Abajo-izquierda (de arriba a abajo): frutas (16x16, la seleccionada con rectb), "[Q/E]",
3 huecos de vida hud_heart / hud_heart_empty + hud_shield al lado si hay escudo,
arma weapon_* + hud_bullet x municion (sin balas en el bate).
Arriba-derecha (panel ui_frame o rect): "NIVEL n/3", hud_skull x fantasmas vivos, hud_note + assets.music_title()
(recortado o con scroll si no cabe).
Arriba-izquierda: puntuacion provisional y cronometro mm:ss.
"""
from __future__ import annotations


def draw_hud(assets, player, enemies, level_cfg, score, seconds: float) -> None:
    raise NotImplementedError
