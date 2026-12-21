"""Puntuacion (docs/GDD_ADDENDUM.md §6). Puro, sin pyxel: tests/test_scoring.py.

Por nivel:
    base = POINTS_PER_KILL * kills
    precision = round(base * hits / shots) si shots > 0 y el nivel no es de bate, si no 0
    mult = primer multiplicador de TIME_BONUS con seconds <= limite, si no 1.0
    nivel = round((base + precision) * mult)
Total = suma de niveles + POINTS_REACH_BOSS si llego a papa + POINTS_HIT_TAKEN * hits_taken, minimo 0.
Los golpes parados por el escudo NO cuentan como hits_taken.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class LevelStats:
    level: int
    melee: bool = False
    kills: int = 0
    shots: int = 0
    hits: int = 0
    hits_taken: int = 0
    seconds: float = 0.0


@dataclass
class ScoreKeeper:
    levels: list[LevelStats] = field(default_factory=list)
    reached_boss: bool = False

    def start_level(self, level: int, melee: bool) -> LevelStats:
        raise NotImplementedError

    def on_events(self, events) -> None:
        """Ev.SHOT/MELEE -> shots/hits, Ev.ENEMY_KILLED -> kills, Ev.PLAYER_HIT(blocked=False) -> hits_taken,
        Ev.BOSS_APPEARS -> reached_boss."""
        raise NotImplementedError

    def tick(self, dt: float) -> None:
        """Suma tiempo al nivel actual (no corre en pausa)."""
        raise NotImplementedError

    @property
    def current(self) -> LevelStats:
        raise NotImplementedError

    def total(self) -> int:
        raise NotImplementedError


def level_score(s: LevelStats) -> int:
    raise NotImplementedError


def time_multiplier(seconds: float) -> float:
    raise NotImplementedError
