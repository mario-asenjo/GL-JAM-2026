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

import math
import random

import pyxel

from game import config as C
from game.assets import sprites
from game.assets.loader import MUSIC_CH
from game.components.boss import Boss
from game.components.effects import Effects
from game.components.player import Player
from game.core import input as I
from game.core.camera import Camera
from game.core.events import Ev, Events
from game.core.grid import dist
from game.core.scene import Scene
from game.core.timer import Timer
from game.systems.ai import Enemies
from game.systems.audio import play_event_sounds
from game.systems.combat import Combat
from game.systems.progression import Phase
from game.systems.scoring import ScoreKeeper
from game.systems.vision import Vision
from game.ui.hud import draw_hud
from game.ui.minimap import draw_minimap
from game.ui.widgets import big_text
from game.world.level import Level
from game.world.tiles import draw_level

T, W, H = C.TILE, C.SCREEN_W, C.SCREEN_H
INTRO_SEC = 1.0
DEAD_SEC = 1.5
LEVEL_NAMES = ["El laberinto podrido", "Turno de noche en el cementerio", "Neón y necrosis"]
GHOST_COLS = {"red": (17, 30), "pink": (24, 25), "cyan": (23, 24), "orange": (18, 19), "lime": (7, 8),
              "purple": (25, 4), "blue": (20, 21), "bone": (9, 10)}


class PlayScene(Scene):
    def __init__(self, app, level_index: int = 0, carry: dict | None = None):
        super().__init__(app)
        carry = carry or {}
        self.index = level_index
        self.cfg = C.LEVELS[level_index]
        self.rng = random.Random()
        self.level = Level(self.cfg, self.rng.randrange(1 << 30))
        self.player = Player(self.level.start, carry.get("lives", C.PLAYER_START_LIVES), carry.get("shield", False))
        self.enemies = Enemies(self.level, self.cfg, self.rng)
        self.combat = Combat(self.cfg)
        self.effects = Effects()
        self.vision = Vision(C.VISION_RADIUS)
        self.camera = Camera()
        self.events = Events()
        self.score: ScoreKeeper = carry.get("score") or ScoreKeeper()
        self.score.start_level(self.cfg.n, melee=self.cfg.weapon == "bat")
        self.boss: Boss | None = None
        self.phase = Phase.INTRO
        self.timer = Timer(INTRO_SEC)
        self.text_chars = 0.0
        self.after_jingle: str | None = None
        self.red_flash = 0
        self.t = 0
        self.player.frozen = True
        self._follow()

    # ------------------------------------------------------------------ ciclo
    def enter(self) -> None:
        pyxel.mouse(False)
        if self.t == 0:
            self.jingle("level_start", self.cfg.music)

    def jingle(self, mid: str, then: str | None) -> None:
        a = self.app.assets
        a.current_music = None
        a.play_music(mid)
        self.after_jingle = then

    def update(self) -> None:
        if I.pressed(I.BACK):
            from game.scenes.pause import PauseScene
            self.app.scenes.push(PauseScene(self.app))
            return
        self.t += 1
        if C.DEBUG:
            self._debug_keys()
        if self.after_jingle and pyxel.play_pos(MUSIC_CH) is None:
            self.app.assets.play_music(self.after_jingle)
            self.after_jingle = None
        p, ev = self.player, self.events
        if self.phase in (Phase.PLAYING, Phase.CLEARED, Phase.BOSS) and not p.dead:
            if I.pressed(I.NEXT_FRUIT):
                p.next_fruit()
                self.app.assets.sfx("menu_move")
            if I.pressed(I.USE_FRUIT) and not p.use_fruit(ev):
                self.app.assets.sfx("shoot_empty")
        p.update(self.level, ev)
        self.combat.update(p, self.level, self.enemies, self.effects, ev, self.boss)
        if self.phase in (Phase.PLAYING, Phase.CLEARED, Phase.DEAD):
            self.enemies.update(self.level, p, ev)
        if self.boss and self.phase in (Phase.BOSS, Phase.DEAD):
            self.boss.update(p, ev)
        self.effects.update()
        self.level.update()
        self._rules()
        self._end_of_frame()
        self._follow()

    def _rules(self) -> None:
        p, lv, ev = self.player, self.level, self.events
        if self.phase in (Phase.PLAYING, Phase.CLEARED):
            self.score.tick(1 / C.FPS)
        if ev.of(Ev.PLAYER_DEAD) and self.phase is not Phase.DEAD:
            self.phase, self.timer = Phase.DEAD, Timer(DEAD_SEC)
            self.app.assets.stop_music()
            self.after_jingle = None
            return
        ph = self.phase
        if ph is Phase.INTRO:
            if self.timer.tick():
                self.phase, p.frozen = Phase.PLAYING, False
        elif ph is Phase.PLAYING:
            if not self.enemies.alive:
                lv.open_exits(self.rng)
                ev.emit(Ev.LEVEL_CLEARED)
                self.after_jingle = self.cfg.music
                self.phase = Phase.CLEARED
        elif ph is Phase.CLEARED:
            if self.cfg.n == len(C.LEVELS):
                if any(dist(p.cell, e) <= C.FINAL_TRIGGER_DIST for e in lv.exits):
                    lv.close_gates()
                    ev.emit(Ev.FINAL_TRIGGER)
                    self.after_jingle = None
                    self.phase, p.frozen, self.text_chars = Phase.TEXT, True, 0.0
            elif p.cell in lv.exits and not p.moving:
                ev.emit(Ev.LEVEL_EXIT)
                carry = {"lives": p.lives, "shield": p.shield, "score": self.score}
                self.app.scenes.goto(PlayScene(self.app, self.index + 1, carry))
        elif ph is Phase.TEXT:
            before = int(self.text_chars)
            self.text_chars += C.BOSS_TEXT_CPS / C.FPS
            if int(self.text_chars) != before and before < len(C.BOSS_TEXT) and C.BOSS_TEXT[before] != " ":
                self.app.assets.sfx("text_blip")
            if self.text_chars >= len(C.BOSS_TEXT):
                self.phase, self.timer = Phase.BOSS_WAIT, Timer(C.BOSS_DELAY_SEC)
        elif ph is Phase.BOSS_WAIT:
            if self.timer.tick():
                self.boss = Boss(lv.start)
                ev.emit(Ev.BOSS_APPEARS)
                self.after_jingle = "boss"
                self.phase, p.frozen = Phase.BOSS, False
        elif ph is Phase.BOSS:
            if self.boss.touches(p):
                p.kill(ev)
                self.phase, self.timer = Phase.DEAD, Timer(DEAD_SEC)
        elif ph is Phase.DEAD:
            if self.timer.tick():
                from game.scenes.gameover import GameOverScene
                self.app.scenes.goto(GameOverScene(self.app, self.score))

    def _end_of_frame(self) -> None:
        ev, sh, fx = self.events, self.app.camera, self.effects
        self.score.on_events(ev)
        play_event_sounds(self.app.assets, ev)
        if ev.of(Ev.SHOT):
            sh.start(C.SHAKE_SHOT, 0.08)
        for d in ev.of(Ev.ENEMY_KILLED):
            g = d["ghost"]
            sh.start(C.SHAKE_HIT, 0.15)
            fx.spawn("text", g.pos[0] + T / 2, g.pos[1] - 2, text=f"+{C.POINTS_PER_KILL}", col=12)
            fx.burst(g.pos[0] + T / 2, g.pos[1] + T / 2, GHOST_COLS.get(g.color, (9,)), n=12)
        for d in ev.of(Ev.PLAYER_HIT):
            sh.start(C.SHAKE_HIT, 0.3)
            if not d["blocked"]:
                self.red_flash = 6
                fx.spawn("text", self.player.pos[0] + T / 2, self.player.pos[1] - 2,
                         text=f"{C.POINTS_HIT_TAKEN}", col=30)
        for d in ev.of(Ev.PICKUP):
            x, y = self.player.pos
            fx.burst(x + T / 2, y + T / 2, (12, 19, 9), n=6, speed=1.5)
        for d in ev.of(Ev.FRUIT_USED):
            x, y = self.player.pos
            fx.burst(x + T / 2, y + T / 2, (24, 12, 25), n=10)
        if ev.of(Ev.BOSS_APPEARS):
            sh.start(C.SHAKE_BOSS, 1.5)
        if self.phase is Phase.BOSS and self.t % 12 == 0:
            sh.start(1, 0.2)  # papa hace temblar el suelo
        if self.red_flash:
            self.red_flash -= 1
        ev.clear()

    def _follow(self) -> None:
        cx, cy = self.player.center
        self.camera.follow(cx, cy, W, H)
        self.vision.set_center((self.player.pos[0] / T, self.player.pos[1] / T))

    def _debug_keys(self) -> None:
        if pyxel.btnp(pyxel.KEY_F1):
            self.debug_clear_level()
        if pyxel.btnp(pyxel.KEY_F2):
            self.debug_goto_exit()
        if pyxel.btnp(pyxel.KEY_F3):
            self.player.lives = min(C.PLAYER_MAX_LIVES, self.player.lives + 1)

    # ------------------------------------------------------------------ debug
    def debug_clear_level(self) -> None:
        for g in self.enemies.alive:
            g.damage(g.hp, self.events)

    def debug_goto_exit(self) -> None:
        if not self.level.exits:
            return
        ex, ey = self.level.exits[0]
        n = self.level.size
        if self.cfg.n == len(C.LEVELS):  # justo dentro de la salida: dispara el final
            ex, ey = min(max(ex, 1), n - 2), min(max(ey, 1), n - 2)
        self.player.place((ex, ey))
        self._follow()

    # ------------------------------------------------------------------ draw
    def draw(self) -> None:
        a, p = self.app.assets, self.player
        boss_time = self.phase in (Phase.TEXT, Phase.BOSS_WAIT, Phase.BOSS) or self.boss is not None
        bg = 3 if boss_time else 1
        pyxel.cls(bg)
        dx, dy = self.app.camera.offset()
        pyxel.camera(round(self.camera.x) + dx, round(self.camera.y) + dy)
        vis = self.vision.visible
        draw_level(a, self.level, self.camera, vis)
        bob = round(math.sin(self.t / 6) * 1.5)
        for (x, y), kind in self.level.pickups.items():
            if vis((x, y)):
                name = sprites.WEAPONS.get(kind) or sprites.FRUITS.get(kind) or "ammo_pack"
                a.blt(x * T, y * T + bob, name)
        self.enemies.draw(a, self.camera, vis)
        p.draw(a, self.camera)
        self.vision.draw_fog(self.camera, bg)
        if self.boss:
            self.boss.draw(a, self.camera)
        self.effects.draw(a, self.camera)
        pyxel.camera()
        if self.red_flash:
            pyxel.dither(0.25 + self.red_flash / 24)
            pyxel.rect(0, 0, W, H, 17)
            pyxel.dither(1.0)
        if p.flash_timer:
            draw_minimap(self.level, p, self.enemies)
        draw_hud(a, p, self.enemies, self.cfg, self.score.total(), sum(s.seconds for s in self.score.levels))
        self._draw_texts()

    def _center(self, s: str, y: int, col: int, big: bool = True) -> None:
        a = self.app.assets
        a.text((W - a.text_width(s, big)) // 2, y, s, col, big=big, border=1)

    def _draw_texts(self) -> None:
        ph = self.phase
        if ph is Phase.INTRO:
            big_text(self.app.assets, W // 2, H // 2 - 80, f"NIVEL {self.cfg.n}", 12, scale=3)
            self._center(LEVEL_NAMES[self.index], H // 2 - 36, 9)
            weapon = {"ak": "Busca la AK", "glock": "Busca la Glock", "bat": "Busca el bate"}[self.cfg.weapon]
            self._center(f"{weapon} y acaba con {self.cfg.enemies} fantasmas", H // 2 + 30, 19, big=False)
        elif ph is Phase.CLEARED and self.t % 40 < 28 and self.level.exit_anim >= 1:
            self._center("¡Salidas abiertas! Busca una puerta en el borde", 60, 8, big=False)
        elif ph in (Phase.TEXT, Phase.BOSS_WAIT) or (ph is Phase.BOSS and self.boss and self.boss.t < 60):
            self._center(C.BOSS_TEXT[:int(self.text_chars)], 40, 30)
        if ph is Phase.BOSS and self.boss and self.boss.t >= 60 and self.t % 30 < 20:
            big_text(self.app.assets, W // 2, 30, "¡CORRE!", 30, scale=3)
