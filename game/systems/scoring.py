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

from game import config as C
from game.core.events import Ev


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
        self.levels.append(LevelStats(level, melee))
        return self.current

    def on_events(self, events) -> None:
        """Ev.SHOT/MELEE -> shots/hits, Ev.ENEMY_KILLED -> kills, Ev.PLAYER_HIT(blocked=False) -> hits_taken,
        Ev.BOSS_APPEARS -> reached_boss."""
        if events.of(Ev.BOSS_APPEARS):
            self.reached_boss = True
        if not self.levels:
            return
        s = self.current
        for d in events.of(Ev.SHOT) + events.of(Ev.MELEE):
            s.shots += 1
            s.hits += bool(d.get("hit"))
        s.kills += len(events.of(Ev.ENEMY_KILLED))
        s.hits_taken += sum(1 for d in events.of(Ev.PLAYER_HIT) if not d.get("blocked"))

    def tick(self, dt: float) -> None:
        """Suma tiempo al nivel actual (no corre en pausa)."""
        if self.levels:
            self.current.seconds += dt

    @property
    def current(self) -> LevelStats:
        return self.levels[-1]

    def hits_taken(self) -> int:
        return sum(s.hits_taken for s in self.levels)

    def total(self) -> int:
        t = sum(level_score(s) for s in self.levels)
        t += C.POINTS_REACH_BOSS * self.reached_boss + C.POINTS_HIT_TAKEN * self.hits_taken()
        return max(0, t)


def level_score(s: LevelStats) -> int:
    base = C.POINTS_PER_KILL * s.kills
    precision = round(base * s.hits / s.shots) if s.shots and not s.melee else 0
    return round((base + precision) * time_multiplier(s.seconds))


def time_multiplier(seconds: float) -> float:
    return next((m for lim, m in C.TIME_BONUS if seconds <= lim), 1.0)
