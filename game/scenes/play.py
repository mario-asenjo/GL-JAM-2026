"""Escena de juego: orquesta nivel, jugador, enemigos, combate, efectos, vision, HUD, puntuacion y fases.

Orden de un frame (update):
    1. ESC -> push(PauseScene)
    2. segun Phase (systems/progression.py): intro / jugando / limpio / final
    3. player.update -> combat.update -> enemies.update -> boss.update -> effects.update -> level.update
    4. reglas: todos muertos -> LEVEL_CLEARED + level.open_exits; pisar salida -> siguiente nivel;
       nivel 3 + salidas abiertas + dist <= FINAL_TRIGGER_DIST -> FINAL_TRIGGER
    5. score.on_events, audio.play_event_sounds, temblores; events.clear()
draw: camara -> tiles -> objetos -> fantasmas -> jugador -> papa -> efectos -> niebla -> minimapa -> HUD -> textos.

    PlayScene(app, level_index=0, carry=None)   # carry: vidas, escudo, ScoreKeeper del nivel anterior

Atributos publicos (los usan los tests): level, player, enemies, phase, score, events, cfg.
Atajos de depuracion (tests/test_smoke.py y tecla F1-F3 solo si DEBUG):
    debug_clear_level()  mata a todos los fantasmas (como si los hubiera matado el jugador)
    debug_goto_exit()    pone al jugador sobre una salida abierta (o a FINAL_TRIGGER_DIST en el nivel 3)
"""
from __future__ import annotations

from game.core.scene import Scene


class PlayScene(Scene):
    def __init__(self, app, level_index: int = 0, carry: dict | None = None):
        super().__init__(app)
        raise NotImplementedError

    def debug_clear_level(self) -> None:
        raise NotImplementedError

    def debug_goto_exit(self) -> None:
        raise NotImplementedError
