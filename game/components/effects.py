"""Efectos visuales de vida corta: bala (bullet_h/v viajando por las celdas del hitscan),
muzzle_flash, bat_swing0..2, hit_spark, ghost_death0..3, texto flotante (+10).

    fx = Effects(); fx.spawn("hit_spark", x, y, frames=6); fx.update(); fx.draw(assets, camera)
"""
from __future__ import annotations


class Effects:
    def __init__(self):
        raise NotImplementedError

    def spawn(self, kind: str, x: float, y: float, **kw) -> None:
        raise NotImplementedError

    def update(self) -> None:
        raise NotImplementedError

    def draw(self, assets, camera) -> None:
        raise NotImplementedError
