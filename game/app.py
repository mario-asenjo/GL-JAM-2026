"""App: arranca pyxel, carga assets y ajustes, y delega en la escena actual.

Contrato (los tests dependen de el):
    app = App(headless=True)   # tests: pyxel.init(headless=True), NO llama a pyxel.run
    app.update(); app.draw()   # un frame (los tests hacen pyxel.flip() entre frames)
    App().run()                # juego real: pyxel.run(self.update, self.draw)

Responsabilidades:
- pyxel.init(SCREEN_W, SCREEN_H, title, fps=FPS, quit_key=pyxel.KEY_NONE, display_scale=ajustes)
- self.assets = Assets(music_set=ajustes["music_set"]); aplicar volumen, brillo, pantalla completa, filtro
- self.settings (game.data.storage), self.highscores
- self.scenes: SceneManager; arranca en TitleScene
- self.camera: temblor de pantalla global (game.core.camera.Shake)
- quit(): pyxel.quit()
"""
from __future__ import annotations

import pyxel

from game import config as C
from game.assets import Assets
from game.core.camera import Shake
from game.core.scene import SceneManager
from game.data import storage

# pyxel.init hace os.chdir(carpeta del fichero que lo llama). En el ejecutable de PyInstaller ese
# fichero es "game\app.py", que no existe en disco -> FileNotFoundError. Llamandolo desde codigo
# sin carpeta, pyxel se queda en "." (las rutas del juego no dependen del cwd: van con __file__).
_pyxel_init = eval(compile("lambda *a, **kw: pyxel.init(*a, **kw)", "pyxel_init", "eval"), {"pyxel": pyxel})


class App:
    def __init__(self, headless: bool = False):
        self.headless = headless
        scale = storage.load_settings(storage.PRE_INIT_DIR)["display_scale"]
        _pyxel_init(C.SCREEN_W, C.SCREEN_H, title=C.TITLE, fps=C.FPS, quit_key=pyxel.KEY_NONE,
                   display_scale=scale, headless=headless or None)
        self.settings = storage.load_settings()
        self.assets = Assets(music_set=self.settings["music_set"])
        self.base_colors = list(pyxel.colors)
        self.camera = Shake()
        self.scenes = SceneManager(self)
        self.apply_settings()
        from game.scenes.title import TitleScene  # las escenas dependen de App, no al reves
        self.scenes.goto(TitleScene(self))

    def run(self) -> None:
        pyxel.run(self.update, self.draw)

    def update(self) -> None:
        self.camera.update()
        self.scenes.update()

    def draw(self) -> None:
        pyxel.camera()
        self.scenes.draw()

    def apply_settings(self) -> None:
        """Volumen (Assets.set_volume), brillo (reescalar pyxel.colors desde la paleta base),
        pantalla completa (pyxel.fullscreen), filtro (pyxel.screen_mode). La escala se guarda y
        se aplica al reiniciar (display_scale en pyxel.init)."""
        s = self.settings
        self.assets.set_volume(music=s["music_volume"], sfx=s["sfx_volume"])
        b = s["brightness"]
        pyxel.colors[:] = ([
            (min(255, round((c >> 16) * b)) << 16) | (min(255, round((c >> 8 & 255) * b)) << 8)
            | min(255, round((c & 255) * b)) for c in self.base_colors])
        self.camera.scale = 1.0 if s["shake"] else 0.0
        if not self.headless:
            pyxel.fullscreen(s["fullscreen"])
            pyxel.screen_mode(s["screen_mode"])

    def save_settings(self) -> None:
        storage.save_settings(self.settings)

    def quit(self) -> None:
        pyxel.quit()
