"""Traduce eventos a efectos de sonido (assets.sfx) y gestiona la musica por estado de juego.

Tabla minima (ids en assets/audio/audio.json):
    SHOT ak/glock -> shoot_ak/shoot_glock · EMPTY -> shoot_empty · MELEE -> bat_swing (+ bat_hit si hit)
    ENEMY_HIT -> enemy_hit · ENEMY_KILLED -> enemy_die · ENEMY_ALERT -> enemy_alert
    PLAYER_HIT blocked -> shield_block, si no player_hurt · PLAYER_DEAD -> player_die
    PICKUP arma -> pickup_weapon, ammo -> pickup_ammo, fruta -> pickup_fruit
    FRUIT_USED -> use_<fruta> · LEVEL_CLEARED -> doors_open + jingle level_clear
    FINAL_TRIGGER -> gate_close (y parar musica) · BOSS_APPEARS -> boss_reveal, boss_roar, luego musica boss
"""
from __future__ import annotations


def play_event_sounds(assets, events) -> None:
    raise NotImplementedError
