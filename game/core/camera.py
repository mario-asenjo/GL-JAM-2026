"""Camara que sigue al jugador (en px, interpolada) + temblor de pantalla (pyxel.camera)."""
from __future__ import annotations


class Camera:
    def __init__(self):
        self.x = 0.0
        self.y = 0.0

    def follow(self, px: float, py: float, screen_w: int, screen_h: int) -> None:
        """Centra el pixel (px, py) en pantalla."""
        raise NotImplementedError

    def world_to_screen(self, wx: float, wy: float) -> tuple[int, int]:
        raise NotImplementedError


class Shake:
    """shake.start(px, sec); cada frame offset() -> (dx, dy) que se pasa a pyxel.camera."""

    def __init__(self):
        raise NotImplementedError

    def start(self, strength: int, sec: float) -> None:
        raise NotImplementedError

    def update(self) -> None:
        raise NotImplementedError

    def offset(self) -> tuple[int, int]:
        raise NotImplementedError
