"""Cola de eventos del frame. Los sistemas emiten; play.py los reparte a puntuacion, audio y HUD
y la vacia al final del frame. Asi nadie depende de nadie."""
from __future__ import annotations

from enum import Enum, auto


class Ev(Enum):
    SHOT = auto()             # data: {"hit": bool, "weapon": str}
    MELEE = auto()            # data: {"hit": bool}
    EMPTY = auto()            # disparo sin balas
    ENEMY_HIT = auto()        # data: {"ghost": Ghost}
    ENEMY_KILLED = auto()     # data: {"ghost": Ghost}
    ENEMY_ALERT = auto()      # un fantasma empieza a perseguir
    PLAYER_HIT = auto()       # data: {"blocked": bool}  (blocked = lo paro el escudo)
    PLAYER_DEAD = auto()
    PICKUP = auto()           # data: {"kind": "ak"|"glock"|"bat"|"ammo"|fruta}
    FRUIT_USED = auto()       # data: {"kind": fruta}
    LEVEL_CLEARED = auto()    # se abren las salidas
    LEVEL_EXIT = auto()       # el jugador pisa una salida
    FINAL_TRIGGER = auto()    # nivel 3: cerca de una salida -> se cierran
    BOSS_APPEARS = auto()


class Events:
    def __init__(self):
        self.items: list[tuple[Ev, dict]] = []

    def emit(self, ev: Ev, **data) -> None:
        self.items.append((ev, data))

    def of(self, ev: Ev) -> list[dict]:
        return [d for e, d in self.items if e is ev]

    def clear(self) -> None:
        self.items.clear()
