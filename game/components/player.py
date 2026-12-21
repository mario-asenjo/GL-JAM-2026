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


class Player:
    def __init__(self, cell: tuple[int, int], lives: int, shield: bool = False):
        raise NotImplementedError

    def update(self, level, events) -> None:
        """Lee core.input.move_dir(); avanza a la celda vecina si es libre (PLAYER_SPEED);
        al llegar a una celda recoge objetos (level.take_pickup) y emite Ev.PICKUP."""
        raise NotImplementedError

    def hurt(self, events) -> None:
        """Si invulnerable no hace nada. Con escudo: lo pierde, Ev.PLAYER_HIT(blocked=True).
        Sin escudo: -1 vida, Ev.PLAYER_HIT(blocked=False); si lives == 0, Ev.PLAYER_DEAD.
        En ambos casos arranca la invencibilidad."""
        raise NotImplementedError

    def use_fruit(self, events) -> None:
        """Usa la fruta seleccionada (Framvida no se gasta con la vida llena). Ev.FRUIT_USED."""
        raise NotImplementedError

    def next_fruit(self) -> None:
        raise NotImplementedError

    def draw(self, assets, camera) -> None:
        raise NotImplementedError
