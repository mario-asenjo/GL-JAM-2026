"""Papa: aparece en la escena final, atraviesa muros hacia el jugador a BOSS_SPEED, invulnerable.
Dibujo: boss0/boss1 alternando, escala BOSS_SCALE (128x128). Al recibir golpes: hit_spark, sin dano.
Acelera con el tiempo (BOSS_ACCEL): huir solo retrasa lo inevitable."""
from __future__ import annotations

import pyxel

from game import config as C

T = C.TILE
TOUCH_PX = 36            # radio de contacto (el cuerpo, no las garras)
HALF = 32                # mitad del sprite 64x64 (la escala es alrededor del centro)


class Boss:
    def __init__(self, cell: tuple[int, int]):
        self.x, self.y = cell[0] * T + T / 2, cell[1] * T + T / 2   # centro en px
        self.speed = C.BOSS_SPEED
        self.t = 0
        self.flash = 0

    def update(self, player, events) -> None:
        self.t += 1
        if self.flash:
            self.flash -= 1
        self.speed += C.BOSS_ACCEL / C.FPS
        px, py = player.center
        dx, dy = px - self.x, py - self.y
        d = max(1e-6, (dx * dx + dy * dy) ** 0.5)
        step = min(d, self.speed * T / C.FPS)
        self.x += dx / d * step
        self.y += dy / d * step

    def covers(self, cell: tuple[int, int]) -> bool:
        cx, cy = cell[0] * T + T / 2, cell[1] * T + T / 2
        return (cx - self.x) ** 2 + (cy - self.y) ** 2 <= (HALF * C.BOSS_SCALE * 0.6) ** 2

    def touches(self, player) -> bool:
        px, py = player.center
        return (px - self.x) ** 2 + (py - self.y) ** 2 <= TOUCH_PX ** 2

    def draw(self, assets, camera) -> None:
        bob = round(pyxel.sin(self.t * 12) * 3)
        if self.flash:
            for c in range(1, 32):
                pyxel.pal(c, 31)
        assets.blt(round(self.x) - HALF, round(self.y) - HALF + bob, f"boss{(self.t // 10) % 2}", scale=C.BOSS_SCALE)
        if self.flash:
            pyxel.pal()
