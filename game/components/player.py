"""Jugador: movimiento por celdas con interpolacion, vidas, escudo, invencibilidad e inventario.

Estado:
    cell (x, y), pos (px, py) interpolada, facing (dx, dy), moving
    lives (empieza PLAYER_START_LIVES, max PLAYER_MAX_LIVES; se conservan entre niveles)
    shield: bool (Nuezcoraza), invuln: Cooldown(INVULNERABLE_SEC)
    weapon: str | None, ammo: int (se resetean al empezar cada nivel)
    fruits: list[str] (orden de recogida), selected: int  (Q rota, E usa)
    flash_timer: Platalinterna activa (2 s)

Dibujo: sprites.player(facing, frame_boca, weapon, shield); parpadea (no dibuja) durante la
invencibilidad cada BLINK_PERIOD_FRAMES; al morir, player_death0..5.
"""
from __future__ import annotations

import pyxel

from game import config as C
from game.assets import sprites
from game.core import input as I
from game.core.events import Ev
from game.core.timer import Cooldown

T = C.TILE
FLASH_SEC = 2.0
DEATH_FRAME_TICKS = 8


class Player:
    def __init__(self, cell: tuple[int, int], lives: int, shield: bool = False):
        self.place(cell)
        self.facing = (1, 0)
        self.lives = lives
        self.shield = shield
        self.invuln = Cooldown(C.INVULNERABLE_SEC)
        self.weapon: str | None = None
        self.ammo = 0
        self.fruits: list[str] = []
        self.selected = 0
        self.flash_timer = 0
        self.anim = 0
        self.dead = False
        self.death_t = 0
        self.frozen = False      # INTRO / texto final: no se mueve

    def place(self, cell: tuple[int, int]) -> None:
        self.cell = cell
        self.target: tuple[int, int] | None = None
        self.t = 0.0
        self.pos = (cell[0] * T, cell[1] * T)

    @property
    def moving(self) -> bool:
        return self.target is not None

    @property
    def near_cell(self) -> tuple[int, int]:
        """Celda en la que esta 'de verdad' a mitad de paso (para disparar y para la niebla)."""
        return self.target if self.target and self.t >= 0.5 else self.cell

    @property
    def center(self) -> tuple[float, float]:
        return self.pos[0] + T / 2, self.pos[1] + T / 2

    def update(self, level, events) -> None:
        """Lee core.input.move_dir(); avanza a la celda vecina si es libre (PLAYER_SPEED);
        al llegar a una celda recoge objetos (level.take_pickup) y emite Ev.PICKUP."""
        self.invuln.update()
        if self.flash_timer:
            self.flash_timer -= 1
        if self.dead:
            self.death_t += 1
            return
        d = None if self.frozen else I.move_dir()
        # con el ataque pulsado se mantiene la direccion: se puede retroceder disparando
        strafe = self.weapon is not None and I.held(I.ATTACK)
        if self.target:
            self.anim += 1
            self.t += C.PLAYER_SPEED / C.FPS
            if self.t >= 1:
                self.cell, self.target = self.target, None
                self.t -= 1
                self._pickup(level, events)
        if not self.target:
            if d and level.is_free(self.cell[0] + d[0], self.cell[1] + d[1]):
                if not strafe:
                    self.facing = d
                self.target = (self.cell[0] + d[0], self.cell[1] + d[1])
            else:
                if d and not strafe:
                    self.facing = d      # girar contra un muro sirve para apuntar
                self.t = 0.0
        x, y = self.cell
        if self.target:
            x += (self.target[0] - x) * self.t
            y += (self.target[1] - y) * self.t
        self.pos = (x * T, y * T)

    def _pickup(self, level, events) -> None:
        kind = level.take_pickup(*self.cell)
        if not kind:
            return
        cfg = level.cfg
        if kind == cfg.weapon:
            self.weapon = kind
            self.ammo += cfg.ammo_in_weapon
        elif kind == "ammo":
            self.ammo += C.AMMO_PACK
        else:
            self.fruits.append(kind)
            self.selected = len(self.fruits) - 1
        events.emit(Ev.PICKUP, kind=kind)

    def hurt(self, events) -> None:
        """Si invulnerable no hace nada. Con escudo: lo pierde, Ev.PLAYER_HIT(blocked=True).
        Sin escudo: -1 vida, Ev.PLAYER_HIT(blocked=False); si lives == 0, Ev.PLAYER_DEAD.
        En ambos casos arranca la invencibilidad."""
        if self.dead or not self.invuln.ready():
            return
        self.invuln.trigger()
        if self.shield:
            self.shield = False
            events.emit(Ev.PLAYER_HIT, blocked=True)
            return
        self.lives -= 1
        events.emit(Ev.PLAYER_HIT, blocked=False)
        if self.lives <= 0:
            self.kill(events)

    def kill(self, events) -> None:
        if not self.dead:
            self.dead = True
            self.lives = max(0, self.lives)
            events.emit(Ev.PLAYER_DEAD)

    def use_fruit(self, events) -> bool:
        """Usa la fruta seleccionada (Framvida no se gasta con la vida llena). Ev.FRUIT_USED."""
        if not self.fruits or self.dead:
            return False
        kind = self.fruits[self.selected]
        if kind == "framvida":
            if self.lives >= C.PLAYER_MAX_LIVES:
                return False
            self.lives += 1
        elif kind == "nuezcoraza":
            if self.shield:
                return False
            self.shield = True
        elif kind == "platalinterna":
            self.flash_timer = round(FLASH_SEC * C.FPS)
        self.fruits.pop(self.selected)
        self.selected = min(self.selected, max(0, len(self.fruits) - 1))
        events.emit(Ev.FRUIT_USED, kind=kind)
        return True

    def next_fruit(self) -> None:
        if self.fruits:
            self.selected = (self.selected + 1) % len(self.fruits)

    def draw(self, assets, camera) -> None:
        x, y = round(self.pos[0]), round(self.pos[1])
        if self.dead:
            assets.blt(x, y, f"player_death{min(5, self.death_t // DEATH_FRAME_TICKS)}")
            return
        if not self.invuln.ready() and (pyxel.frame_count // C.BLINK_PERIOD_FRAMES) % 2:
            return
        frame = (0, 1, 2, 1)[(self.anim // C.MOUTH_ANIM_FRAMES) % 4] if self.moving else 0
        assets.blt(x, y, sprites.player(self.facing, frame, self.weapon, self.shield))
