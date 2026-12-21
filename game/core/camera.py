"""Camara que sigue al jugador (en px, interpolada) + temblor de pantalla (pyxel.camera)."""
from __future__ import annotations

import random

from game import config as C


class Camera:
    def __init__(self):
        self.x = 0.0
        self.y = 0.0

    def follow(self, px: float, py: float, screen_w: int, screen_h: int) -> None:
        """Centra el pixel (px, py) en pantalla."""
        self.x = px - screen_w / 2
        self.y = py - screen_h / 2

    def world_to_screen(self, wx: float, wy: float) -> tuple[int, int]:
        return round(wx - self.x), round(wy - self.y)


class Shake:
    """shake.start(px, sec); cada frame offset() -> (dx, dy) que se pasa a pyxel.camera."""

    def __init__(self):
        self.strength = 0.0
        self.frames = 0
        self.total = 1
        self.scale = 1.0  # 0 = sin temblor (accesibilidad)

    def start(self, strength: int, sec: float) -> None:
        # un temblor flojo no recorta a uno fuerte que sigue en marcha
        if strength * sec >= self.strength * self.frames / C.FPS:
            self.strength, self.frames = strength, max(1, round(sec * C.FPS))
            self.total = self.frames

    def update(self) -> None:
        if self.frames:
            self.frames -= 1

    def offset(self) -> tuple[int, int]:
        if not self.frames:
            return 0, 0
        s = round(self.strength * self.scale * self.frames / self.total)
        return random.randint(-s, s), random.randint(-s, s)
