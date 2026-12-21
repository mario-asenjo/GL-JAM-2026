"""Ataques del jugador (docs/GDD_ADDENDUM.md §2). Se llama cuando input.ATTACK y la cadencia lo permite.

- AK / Glock: si ammo == 0 -> Ev.EMPTY. Si no, ammo -= 1 y hitscan con grid.line_cells desde el jugador
  en su direccion hasta cfg.weapon_range: el primer fantasma recibe cfg.damage. Ev.SHOT(hit=...).
  Efectos: muzzle_flash, bala viajando por las celdas, hit_spark; temblor SHAKE_SHOT.
- Bate: celda contigua; si hay fantasma, damage con knockback (cfg.knockback). Ev.MELEE(hit=...). bat_swing0..2.
- Sin arma: no hace nada.
- Contra papa: hit_spark, sin dano.
Manteniendo pulsado el ataque se dispara en automatico a la cadencia del arma. El temblor lo pone
PlayScene a partir de los eventos.
"""
from __future__ import annotations

from game import config as C
from game.core import input as I
from game.core.events import Ev
from game.core.grid import line_cells
from game.core.timer import Cooldown

T = C.TILE
ROTATE = {(1, 0): 0, (0, 1): 90, (-1, 0): 180, (0, -1): 270}


class Combat:
    def __init__(self, cfg):
        self.cfg = cfg
        self.cd = Cooldown(1 / cfg.fire_rate)

    def update(self, player, level, enemies, effects, events, boss=None) -> None:
        self.cd.update()
        if player.dead or player.frozen or not player.weapon or not self.cd.ready() or not I.held(I.ATTACK):
            return
        self.cd.trigger()
        if player.weapon == "bat":
            self._melee(player, level, enemies, effects, events, boss)
        else:
            self._shoot(player, level, enemies, effects, events, boss)

    def _boss_hit(self, boss, cells, effects) -> bool:
        if boss is None:
            return False
        for c in cells:
            if boss.covers(c):
                effects.spawn("hit_spark", c[0] * T, c[1] * T + 2)
                boss.flash = 3
                return True
        return False

    def _shoot(self, player, level, enemies, effects, events, boss) -> None:
        if player.ammo <= 0:
            events.emit(Ev.EMPTY)
            return
        player.ammo -= 1
        o, d = player.near_cell, player.facing
        cells = [o] + line_cells(o, d, self.cfg.weapon_range, level.is_free)
        hit_cell, ghost = cells[-1], None
        for c in cells:
            ghost = enemies.at(c)
            if ghost:
                hit_cell = c
                break
        px, py = player.pos
        effects.spawn("muzzle_flash", px + 4 + d[0] * 12, py + 4 + d[1] * 12)
        end = (hit_cell[0] * T + 4 + d[0] * 4, hit_cell[1] * T + 4 + d[1] * 4)
        effects.spawn("bullet", px + 4 + d[0] * 10, py + 4 + d[1] * 10, to=end, vertical=d[0] == 0)
        if ghost:
            ghost.damage(self.cfg.damage, events)
            effects.spawn("hit_spark", ghost.pos[0], ghost.pos[1] + 2, frames=6)
        elif not self._boss_hit(boss, cells, effects):
            effects.spawn("hit_spark", end[0] - 4, end[1] - 4, frames=3)  # chispa contra el muro
        events.emit(Ev.SHOT, hit=ghost is not None, weapon=player.weapon)

    def _melee(self, player, level, enemies, effects, events, boss) -> None:
        o, d = player.near_cell, player.facing
        front = (o[0] + d[0], o[1] + d[1])
        ghost = enemies.at(front) or enemies.at(o)
        effects.spawn("bat_swing", player.pos[0] + d[0] * 12, player.pos[1] + d[1] * 12, rotate=ROTATE[d])
        if ghost:
            ghost.damage(self.cfg.damage, events, knockback=d, level=level)
            effects.spawn("hit_spark", ghost.pos[0], ghost.pos[1] + 2)
        else:
            self._boss_hit(boss, [o, front], effects)
        events.emit(Ev.MELEE, hit=ghost is not None)
