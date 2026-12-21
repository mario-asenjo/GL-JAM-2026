"""Temporizadores en frames (FPS fijo): Timer(sec).tick() -> True al vencer; Cooldown para cadencias."""
from __future__ import annotations


class Timer:
    def __init__(self, sec: float, fps: int = 30):
        raise NotImplementedError

    def tick(self) -> bool:
        raise NotImplementedError

    @property
    def done(self) -> bool:
        raise NotImplementedError

    @property
    def progress(self) -> float:
        """0..1"""
        raise NotImplementedError


class Cooldown:
    """ready() / trigger() para cadencias de disparo e invencibilidad."""

    def __init__(self, sec: float, fps: int = 30):
        raise NotImplementedError

    def update(self) -> None:
        raise NotImplementedError

    def ready(self) -> bool:
        raise NotImplementedError

    def trigger(self) -> None:
        raise NotImplementedError
