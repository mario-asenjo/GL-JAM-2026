"""IA de los fantasmas (docs/GDD_ADDENDUM.md §3).

- Aparecen repartidos en level.spawns (2 por esquina si hay mas de 4).
- PATROL: en cada cruce elige direccion al azar sin dar media vuelta (salvo callejon), a cfg.ghost_patrol_speed.
- CHASE si dist(jugador) <= CHASE_START (emite Ev.ENEMY_ALERT al entrar); vuelve a PATROL si > CHASE_STOP.
  Recalcula el siguiente paso con grid.next_step cada CHASE_REPATH_SEC, a cfg.ghost_chase_speed.
- Si toca al jugador: player.hurt(events) y el fantasma queda FROZEN GHOST_FREEZE_AFTER_HIT_SEC.

Implementacion: en vez de un next_step por fantasma, un unico mapa BFS desde el jugador
(recalculado cada CHASE_REPATH_SEC) sirve a todos los que persiguen: bajan por el gradiente.
"""
from __future__ import annotations

from game import config as C
from game.assets.sprites import GHOST_COLORS
from game.components.ghost import Ghost
from game.core.events import Ev
from game.core.grid import DIRS, bfs, dist

T = C.TILE
CONTACT_PX = 11
SPAWN_STAGGER_SEC = 1.5   # el 2.o fantasma de cada esquina sale mas tarde


class Enemies:
    def __init__(self, level, cfg, rng):
        self.cfg = cfg
        self.rng = rng
        self.ghosts: list[Ghost] = []
        for i in range(cfg.enemies):
            g = Ghost(level.spawns[i % len(level.spawns)], GHOST_COLORS[i % len(GHOST_COLORS)], cfg.enemy_hp)
            g.dir = rng.choice(DIRS)
            g.freeze("FROZEN", C.GHOST_WAKE_SEC + SPAWN_STAGGER_SEC * (i // len(level.spawns)))
            self.ghosts.append(g)
        self.flow: dict = {}
        self.flow_from = None
        self.repath = 0

    @property
    def alive(self) -> list:
        return [g for g in self.ghosts if g.alive]

    def at(self, cell: tuple[int, int]):
        """Fantasma vivo en esa celda (o None)."""
        return next((g for g in self.ghosts if g.occupies(cell)), None)

    def _walkable(self, level):
        return lambda x, y: level.is_free(x, y) and (x, y) not in level.exits

    def update(self, level, player, events) -> None:
        free = self._walkable(level)
        self.repath -= 1
        if self.repath <= 0 or self.flow_from is None:
            self.repath = round(C.CHASE_REPATH_SEC * C.FPS)
            if self.flow_from != player.near_cell:
                self.flow_from = player.near_cell
                self.flow = bfs(self.flow_from, free, level.size, level.size)
        for g in self.ghosts:
            g.update_anim()
            if not g.alive:
                continue
            if g.state in ("FROZEN", "STUNNED"):
                g.timer -= 1
                if g.timer > 0:
                    continue
                g.state = "PATROL"
            d = dist(g.cell, player.cell)
            if g.state == "PATROL" and d <= C.CHASE_START and not player.dead:
                g.state, g.alert = "CHASE", 24
                events.emit(Ev.ENEMY_ALERT)
            elif g.state == "CHASE" and (d > C.CHASE_STOP or player.dead):
                g.state = "PATROL"
            if g.target is None:
                self._choose(g, free)
            if g.target is not None:
                speed = self.cfg.ghost_chase_speed if g.state == "CHASE" else self.cfg.ghost_patrol_speed
                g.t += speed / C.FPS
                if g.t >= 1:
                    g.cell, g.target, g.t = g.target, None, 0.0
                    self._choose(g, free)
                x, y = g.cell
                if g.target:
                    x += (g.target[0] - x) * g.t
                    y += (g.target[1] - y) * g.t
                g.pos = (x * T, y * T)
            self._contact(g, player, events)
        self.ghosts = [g for g in self.ghosts if not g.gone]

    def _choose(self, g: Ghost, free) -> None:
        x, y = g.cell
        opts = [d for d in DIRS if free(x + d[0], y + d[1])]
        if not opts:
            return
        if g.state == "CHASE" and self.flow and (len(opts) < 3 or self.rng.random() >= C.CHASE_MISTAKE):
            best = min(opts, key=lambda d: self.flow.get((x + d[0], y + d[1]), 1 << 30))
            if (x + best[0], y + best[1]) in self.flow:
                g.dir = best
                g.target = (x + best[0], y + best[1])
                return
        back = (-g.dir[0], -g.dir[1])
        fwd = [d for d in opts if d != back] or opts
        g.dir = self.rng.choice(fwd)
        g.target = (x + g.dir[0], y + g.dir[1])

    def _contact(self, g: Ghost, player, events) -> None:
        if player.dead or g.state == "STUNNED":
            return
        if abs(g.pos[0] - player.pos[0]) < CONTACT_PX and abs(g.pos[1] - player.pos[1]) < CONTACT_PX:
            if player.invuln.ready():
                player.hurt(events)
                g.freeze("FROZEN", C.GHOST_FREEZE_AFTER_HIT_SEC)

    def draw(self, assets, camera, visible) -> None:
        for g in self.ghosts:
            if visible((g.pos[0] / T, g.pos[1] / T)):
                g.draw(assets, camera)
