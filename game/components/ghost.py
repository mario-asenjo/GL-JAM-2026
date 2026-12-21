"""Fantasma zombi: posicion por celdas, vida, estado (PATROL / CHASE / FROZEN / STUNNED / DYING).

Dibujo: sprites.ghost(color, dir, frame); destello blanco 2 frames al recibir dano
(pyxel.pal(c, 31) para todos los colores); al morir ghost_death0..3 y desaparece.
La logica de decision esta en systems/ai.py.
"""
from __future__ import annotations

import pyxel

from game import config as C
from game.assets import sprites
from game.core.events import Ev

T = C.TILE
FLASH_FRAMES = 3
DEATH_TICKS = 5          # frames por frame de ghost_death0..3
ALERT_FRAMES = 24


class Ghost:
    def __init__(self, cell: tuple[int, int], color: str, hp: int):
        self.cell = cell
        self.target: tuple[int, int] | None = None
        self.t = 0.0
        self.pos = (cell[0] * T, cell[1] * T)
        self.dir = (0, 1)
        self.color = color
        self.hp = self.max_hp = hp
        self.state = "PATROL"
        self.timer = 0           # frames restantes de FROZEN / STUNNED
        self.flash = 0
        self.death = 0
        self.alert = 0

    @property
    def alive(self) -> bool:
        return self.hp > 0

    @property
    def gone(self) -> bool:
        return not self.alive and self.death >= 4 * DEATH_TICKS

    def occupies(self, cell) -> bool:
        return self.alive and (self.cell == cell or self.target == cell)

    def freeze(self, state: str, sec: float) -> None:
        self.state, self.timer = state, round(sec * C.FPS)

    def damage(self, n: int, events, knockback: tuple[int, int] | None = None, level=None) -> None:
        """Resta vida; con knockback=(dx,dy) lo empuja hasta cfg.knockback celdas (para en muro) y lo
        aturde GHOST_STUN_SEC. Emite Ev.ENEMY_HIT o Ev.ENEMY_KILLED."""
        if not self.alive:
            return
        self.hp -= n
        self.flash = FLASH_FRAMES
        if not self.alive:
            self.state = "DYING"
            events.emit(Ev.ENEMY_KILLED, ghost=self)
            return
        events.emit(Ev.ENEMY_HIT, ghost=self)
        if knockback and level:
            self.target, self.t = None, 0.0
            for _ in range(level.cfg.knockback):
                nxt = (self.cell[0] + knockback[0], self.cell[1] + knockback[1])
                if not level.is_free(*nxt) or nxt in level.exits:
                    break
                self.cell = nxt
            self.freeze("STUNNED", C.GHOST_STUN_SEC)

    def update_anim(self) -> None:
        if self.flash:
            self.flash -= 1
        if self.alert:
            self.alert -= 1
        if not self.alive:
            self.death += 1
        if self.target is None:  # sin paso en curso: se desliza a su celda (empujones del bate)
            tx, ty = self.cell[0] * T, self.cell[1] * T
            px, py = self.pos
            self.pos = (px + max(-8, min(8, tx - px)), py + max(-8, min(8, ty - py)))

    def draw(self, assets, camera) -> None:
        x, y = round(self.pos[0]), round(self.pos[1])
        if not self.alive:
            assets.blt(x, y, f"ghost_death{min(3, self.death // DEATH_TICKS)}")
            return
        if self.state == "STUNNED":
            x += (pyxel.frame_count % 4 < 2) * 2 - 1
        if self.flash:
            for c in range(1, 32):
                pyxel.pal(c, 31)
        assets.blt(x, y, sprites.ghost(self.color, self.dir, pyxel.frame_count // C.GHOST_ANIM_FRAMES))
        if self.flash:
            pyxel.pal()
        if self.alert:
            assets.text(x + 6, y - 12 - min(4, (ALERT_FRAMES - self.alert)), "!", 30, border=1)
        if self.max_hp > 1 and self.hp < self.max_hp:  # barra de vida pequena
            pyxel.rect(x + 2, y - 3, 12, 2, 2)
            pyxel.rect(x + 2, y - 3, round(12 * self.hp / self.max_hp), 2, 30)
