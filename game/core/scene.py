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
        self.app = app
        self.stack: list[Scene] = []

    @property
    def current(self) -> Scene:
        return self.stack[-1]

    def goto(self, scene: Scene) -> None:
        while self.stack:
            self.stack.pop().exit()
        self.stack.append(scene)
        scene.enter()

    def push(self, scene: Scene) -> None:
        self.stack.append(scene)
        scene.enter()

    def pop(self) -> None:
        self.stack.pop().exit()
        if self.stack:
            self.stack[-1].enter()

    def update(self) -> None:
        if self.stack:
            self.current.update()

    def draw(self) -> None:
        i = len(self.stack) - 1
        while i > 0 and self.stack[i].draws_below:
            i -= 1
        for s in self.stack[i:]:
            s.draw()
