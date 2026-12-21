"""Puntuacion (game/systems/scoring.py) segun docs/GDD_ADDENDUM.md §6."""
from game.core.events import Ev, Events
from game.systems import scoring as S


def test_time_multiplier():
    assert S.time_multiplier(90) == 1.5
    assert S.time_multiplier(180) == 1.5
    assert S.time_multiplier(181) == 1.25
    assert S.time_multiplier(300) == 1.25
    assert S.time_multiplier(301) == 1.0


def test_level_score():
    s = S.LevelStats(level=1, kills=4, shots=10, hits=8, seconds=150)
    assert S.level_score(s) == round((40 + round(40 * 8 / 10)) * 1.5)  # 108
    assert S.level_score(S.LevelStats(level=3, melee=True, kills=8, shots=20, hits=10, seconds=400)) == 80
    assert S.level_score(S.LevelStats(level=1)) == 0


def test_total_with_events():
    k = S.ScoreKeeper()
    k.start_level(1, melee=False)
    ev = Events()
    for hit in (True, True, False):
        ev.emit(Ev.SHOT, hit=hit, weapon="ak")
    ev.emit(Ev.ENEMY_KILLED, ghost=None)
    ev.emit(Ev.PLAYER_HIT, blocked=False)
    ev.emit(Ev.PLAYER_HIT, blocked=True)
    k.on_events(ev)
    k.tick(400)
    assert (k.current.shots, k.current.hits, k.current.kills, k.current.hits_taken) == (3, 2, 1, 1)
    assert k.total() == round(10 + round(10 * 2 / 3)) - 5  # 12
    ev = Events()
    ev.emit(Ev.BOSS_APPEARS)
    k.on_events(ev)
    assert k.total() == 112


def test_never_negative():
    k = S.ScoreKeeper()
    k.start_level(1, melee=False)
    ev = Events()
    for _ in range(5):
        ev.emit(Ev.PLAYER_HIT, blocked=False)
    k.on_events(ev)
    assert k.total() == 0
