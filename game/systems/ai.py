"""IA de los fantasmas (docs/GDD_ADDENDUM.md §3).

- Aparecen repartidos en level.spawns (2 por esquina si hay mas de 4).
- PATROL: en cada cruce elige direccion al azar sin dar media vuelta (salvo callejon), a cfg.ghost_patrol_speed.
- CHASE si dist(jugador) <= CHASE_START (emite Ev.ENEMY_ALERT al entrar); vuelve a PATROL si > CHASE_STOP.
  Recalcula el siguiente paso con grid.next_step cada CHASE_REPATH_SEC, a cfg.ghost_chase_speed.
- Si toca al jugador: player.hurt(events) y el fantasma queda FROZEN GHOST_FREEZE_AFTER_HIT_SEC.
"""
from __future__ import annotations


class Enemies:
    def __init__(self, level, cfg, rng):
        raise NotImplementedError

    @property
    def alive(self) -> list:
        raise NotImplementedError

    def at(self, cell: tuple[int, int]):
        """Fantasma vivo en esa celda (o None)."""
        raise NotImplementedError

    def update(self, level, player, events) -> None:
        raise NotImplementedError

    def draw(self, assets, camera, visible) -> None:
        raise NotImplementedError
