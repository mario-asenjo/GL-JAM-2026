"""Estados de la partida dentro de PlayScene y paso de nivel (docs/ARCHITECTURE.md, maquina de estados).

    INTRO (jingle level_start, 1 s) -> PLAYING -> CLEARED (salidas abiertas) -> next level / FINAL
    FINAL: FINAL_TRIGGER -> TEXT (texto letra a letra) -> BOSS_WAIT (BOSS_DELAY_SEC) -> BOSS -> DEAD
    DEAD (animacion player_death 1.5 s) -> GameOverScene(score)

Lo que pasa entre niveles: vidas y escudo se conservan; arma, municion y frutas se pierden
(las frutas son "1 por nivel").
"""
from __future__ import annotations

from enum import Enum, auto


class Phase(Enum):
    INTRO = auto()
    PLAYING = auto()
    CLEARED = auto()
    TEXT = auto()
    BOSS_WAIT = auto()
    BOSS = auto()
    DEAD = auto()


