"""HUD de juego (docs/GDD_ADDENDUM.md §8, ver assets/preview/mockup_*.png).

Abajo-izquierda (de arriba a abajo): frutas (16x16, la seleccionada con rectb), "[Q/E]",
3 huecos de vida hud_heart / hud_heart_empty + hud_shield al lado si hay escudo,
arma weapon_* + hud_bullet x municion (sin balas en el bate).
Arriba-derecha (panel ui_frame o rect): "NIVEL n/3", hud_skull x fantasmas vivos, hud_note + assets.music_title()
(recortado o con scroll si no cabe).
Arriba-izquierda: puntuacion provisional y cronometro mm:ss.
"""
from __future__ import annotations

import pyxel

from game import config as C
from game.assets import sprites

W, H = C.SCREEN_W, C.SCREEN_H
PANEL_W = 110


def fmt_time(seconds: float) -> str:
    s = int(seconds)
    return f"{s // 60:02d}:{s % 60:02d}"


def draw_hud(assets, player, enemies, level_cfg, score, seconds: float) -> None:
    t = pyxel.frame_count
    # arriba-izquierda
    assets.text(6, 6, f"SCORE {score:05d}", 9, border=1)
    assets.text(6, 20, fmt_time(seconds), 28, border=1)
    # arriba-derecha
    px = W - PANEL_W - 4
    pyxel.rect(px, 4, PANEL_W, 46, 1)
    pyxel.rectb(px, 4, PANEL_W, 46, 6)
    assets.text(px + 6, 8, f"NIVEL {level_cfg.n}/{len(C.LEVELS)}", 9)
    assets.blt(px + 6, 22, "hud_skull")
    assets.text(px + 18, 21, f"x {len(enemies.alive)}", 9)
    assets.blt(px + 6, 35, "hud_note")
    title = assets.music_title()
    tw, room = assets.text_width(title), PANEL_W - 24
    pyxel.clip(px + 18, 32, room, 14)
    off = (t // 2) % (tw + 30) if tw > room else 0
    assets.text(px + 18 - off, 34, title, 7)
    if tw > room:
        assets.text(px + 18 - off + tw + 30, 34, title, 7)
    pyxel.clip()
    # abajo-izquierda
    by = H - 74
    for k, f in enumerate(player.fruits):
        x = 6 + k * 20
        assets.blt(x, by, sprites.FRUITS[f])
        if k == player.selected:
            pyxel.rectb(x - 2, by - 2, 20, 20, 12 if (t // 8) % 2 else 19)
    if player.fruits:
        assets.text(6, by + 19, "[Q/E]", 10, border=1)
    for k in range(C.PLAYER_MAX_LIVES):
        assets.blt(6 + k * 10, by + 34, "hud_heart" if k < player.lives else "hud_heart_empty")
    if player.shield:
        assets.blt(6 + C.PLAYER_MAX_LIVES * 10 + 2, by + 34, "hud_shield")
    if player.weapon:
        assets.blt(6, by + 48, sprites.WEAPONS[player.weapon])
        if player.weapon != "bat":
            assets.blt(26, by + 52, "hud_bullet")
            empty = player.ammo == 0
            col = 30 if empty and (t // 6) % 2 else 9
            assets.text(36, by + 51, f"x {player.ammo}" + ("  ¡SIN BALAS!" if empty else ""), col, border=1)
