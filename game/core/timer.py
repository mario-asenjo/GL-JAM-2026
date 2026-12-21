"""Temporizadores en frames (FPS fijo): Timer(sec).tick() -> True al vencer; Cooldown para cadencias."""
from __future__ import annotations


class Timer:
    def __init__(self, sec: float, fps: int = 30):
        self.total = max(1, round(sec * fps))
        self.left = self.total

    def tick(self) -> bool:
        if self.left > 0:
            self.left -= 1
            return self.left == 0
        return False

    @property
    def done(self) -> bool:
        return self.left == 0

    @property
    def progress(self) -> float:
        """0..1"""
        return 1 - self.left / self.total


class Cooldown:
    """ready() / trigger() para cadencias de disparo e invencibilidad."""

    def __init__(self, sec: float, fps: int = 30):
        self.total = max(1, round(sec * fps))
        self.left = 0

    def update(self) -> None:
        if self.left > 0:
            self.left -= 1

    def ready(self) -> bool:
        return self.left == 0

    def trigger(self) -> None:
        self.left = self.total
