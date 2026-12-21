"""Ataques del jugador (docs/GDD_ADDENDUM.md §2). Se llama cuando input.ATTACK y la cadencia lo permite.

- AK / Glock: si ammo == 0 -> Ev.EMPTY. Si no, ammo -= 1 y hitscan con grid.line_cells desde el jugador
  en su direccion hasta cfg.weapon_range: el primer fantasma recibe cfg.damage. Ev.SHOT(hit=...).
  Efectos: muzzle_flash, bala viajando por las celdas, hit_spark; temblor SHAKE_SHOT.
- Bate: celda contigua; si hay fantasma, damage con knockback (cfg.knockback). Ev.MELEE(hit=...). bat_swing0..2.
- Sin arma: no hace nada.
- Contra papa: hit_spark, sin dano.
"""
from __future__ import annotations


class Combat:
    def __init__(self, cfg):
        raise NotImplementedError

    def update(self, player, level, enemies, effects, events, boss=None) -> None:
        raise NotImplementedError
