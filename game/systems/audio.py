"""Traduce eventos a efectos de sonido (assets.sfx) y gestiona la musica por estado de juego.

Tabla minima (ids en assets/audio/audio.json):
    SHOT ak/glock -> shoot_ak/shoot_glock · EMPTY -> shoot_empty · MELEE -> bat_swing (+ bat_hit si hit)
    ENEMY_HIT -> enemy_hit · ENEMY_KILLED -> enemy_die · ENEMY_ALERT -> enemy_alert
    PLAYER_HIT blocked -> shield_block, si no player_hurt · PLAYER_DEAD -> player_die
    PICKUP arma -> pickup_weapon, ammo -> pickup_ammo, fruta -> pickup_fruit
    FRUIT_USED -> use_<fruta> · LEVEL_CLEARED -> doors_open + jingle level_clear
    FINAL_TRIGGER -> gate_close (y parar musica) · BOSS_APPEARS -> boss_reveal, boss_roar, luego musica boss
La vuelta a la musica tras un jingle la hace PlayScene (sabe que musica toca).
"""
from __future__ import annotations

from game.core.events import Ev

WEAPONS = {"ak", "glock", "bat"}


def event_sounds(events) -> list[str]:
    """Efectos de este frame, del mas importante al menos (solo hay 3 canales de efectos)."""
    out: list[str] = []
    for ev, d in events.items:
        if ev is Ev.PLAYER_DEAD:
            out.append("player_die")
        elif ev is Ev.PLAYER_HIT:
            out.append("shield_block" if d.get("blocked") else "player_hurt")
        elif ev is Ev.FINAL_TRIGGER:
            out.append("gate_close")
        elif ev is Ev.BOSS_APPEARS:
            out.append("boss_roar")
        elif ev is Ev.LEVEL_CLEARED:
            out.append("doors_open")
        elif ev is Ev.ENEMY_KILLED:
            out.append("enemy_die")
        elif ev is Ev.ENEMY_HIT:
            out.append("enemy_hit")
        elif ev is Ev.SHOT:
            out.append("shoot_" + d.get("weapon", "ak"))
        elif ev is Ev.MELEE:
            out.append("bat_hit" if d.get("hit") else "bat_swing")
        elif ev is Ev.EMPTY:
            out.append("shoot_empty")
        elif ev is Ev.PICKUP:
            k = d.get("kind")
            out.append("pickup_weapon" if k in WEAPONS else "pickup_ammo" if k == "ammo" else "pickup_fruit")
        elif ev is Ev.FRUIT_USED:
            out.append("use_" + d["kind"])
        elif ev is Ev.ENEMY_ALERT:
            out.append("enemy_alert")
    order = ["player_die", "player_hurt", "shield_block", "gate_close", "boss_roar", "doors_open", "enemy_die",
             "use_platalinterna", "use_framvida", "use_nuezcoraza", "pickup_weapon", "pickup_fruit", "pickup_ammo",
             "bat_hit", "enemy_hit", "enemy_alert", "shoot_ak", "shoot_glock", "bat_swing", "shoot_empty"]
    return sorted(dict.fromkeys(out), key=order.index)[:3]


def play_event_sounds(assets, events) -> None:
    for sid in event_sounds(events):
        assets.sfx(sid)
    if events.of(Ev.LEVEL_CLEARED):
        assets.play_music("level_clear")
    if events.of(Ev.FINAL_TRIGGER):
        assets.stop_music()
    if events.of(Ev.BOSS_APPEARS):
        assets.play_music("boss_reveal")
