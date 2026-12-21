"""Utilidades de test. pyxel se inicia UNA vez por sesion en modo headless (sin ventana ni audio real)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


@pytest.fixture(scope="session")
def app():
    from game.app import App
    return App(headless=True)


class Driver:
    """Simula frames y teclas: drv.press(pyxel.KEY_RETURN); drv.run(30)."""

    def __init__(self, app):
        import pyxel
        self.pyxel = pyxel
        self.app = app
        self.held: set[int] = set()

    def frame(self, press=(), hold=()):
        px = self.pyxel
        px.flip()
        for k in list(self.held):
            if k not in hold:
                px.set_btn(k, False)
                self.held.discard(k)
        for k in (*press, *hold):
            px.set_btn(k, True)
        self.app.update()
        self.app.draw()
        for k in press:
            if k not in hold:
                px.set_btn(k, False)
        self.held |= set(hold)

    def run(self, n, hold=()):
        for _ in range(n):
            self.frame(hold=hold)

    def press(self, key, after=2):
        self.frame(press=(key,))
        self.run(after)

    @property
    def scene(self):
        return self.app.scenes.current


@pytest.fixture
def drv(app):
    return Driver(app)
