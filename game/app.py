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


class App:
    def __init__(self, headless: bool = False):
        raise NotImplementedError

    def run(self) -> None:
        raise NotImplementedError

    def update(self) -> None:
        raise NotImplementedError

    def draw(self) -> None:
        raise NotImplementedError

    def apply_settings(self) -> None:
        """Volumen (Assets.set_volume), brillo (reescalar pyxel.colors desde la paleta base),
        pantalla completa (pyxel.fullscreen), filtro (pyxel.screen_mode). La escala se guarda y
        se aplica al reiniciar (display_scale en pyxel.init)."""
        raise NotImplementedError

    def quit(self) -> None:
        raise NotImplementedError
