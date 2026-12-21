"""Escenas y gestor de escenas (pila: la pausa se apila sobre el juego)."""
from __future__ import annotations


class Scene:
    """Base de todas las pantallas. `app` da acceso a assets, ajustes, scenes, camera."""

    def __init__(self, app):
        self.app = app

    def enter(self) -> None:
        """Al entrar o volver a ser la escena de arriba (p. ej. poner su musica)."""

    def exit(self) -> None:
        """Al salir."""

    def update(self) -> None: ...

    def draw(self) -> None: ...

    draws_below = False  # True en escenas superpuestas (pausa) para dibujar la de debajo


class SceneManager:
    """goto(s) reemplaza toda la pila; push(s) apila (pausa, ajustes desde pausa); pop() vuelve."""

    def __init__(self, app):
        raise NotImplementedError

    @property
    def current(self) -> Scene:
        raise NotImplementedError

    def goto(self, scene: Scene) -> None:
        raise NotImplementedError

    def push(self, scene: Scene) -> None:
        raise NotImplementedError

    def pop(self) -> None:
        raise NotImplementedError

    def update(self) -> None:
        raise NotImplementedError

    def draw(self) -> None:
        raise NotImplementedError
