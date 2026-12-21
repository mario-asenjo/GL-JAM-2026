"""Recorrido completo sin ventana: menu -> 3 niveles -> papa -> Game Over -> highscores.
Usa los atajos debug_* de PlayScene. Si esto pasa, el juego se puede jugar de principio a fin."""
import pyxel

from game import config as C
from game.scenes.gameover import GameOverScene
from game.scenes.highscores import HighscoresScene
from game.scenes.pause import PauseScene
from game.scenes.play import PlayScene
from game.scenes.title import TitleScene
from game.systems.progression import Phase


def test_full_run(drv, tmp_path, monkeypatch):
    monkeypatch.setattr("game.data.storage.data_dir", lambda: tmp_path)
    drv.run(5)
    assert isinstance(drv.scene, TitleScene)
    drv.press(pyxel.KEY_RETURN, after=40)                 # Jugar
    assert isinstance(drv.scene, PlayScene)
    play = drv.scene
    assert play.player.lives == C.PLAYER_START_LIVES

    for key in (pyxel.KEY_D, pyxel.KEY_S, pyxel.KEY_A, pyxel.KEY_W):  # moverse y atacar no rompe nada
        drv.run(15, hold=(key,))
        drv.press(pyxel.KEY_RETURN)

    drv.press(pyxel.KEY_ESCAPE)
    assert isinstance(drv.scene, PauseScene)
    drv.press(pyxel.KEY_ESCAPE)
    assert drv.scene is play

    for n in (1, 2):                                      # niveles 1 y 2
        drv.scene.debug_clear_level()
        drv.run(60)
        assert drv.scene.phase is Phase.CLEARED
        drv.scene.debug_goto_exit()
        drv.run(60)
        assert isinstance(drv.scene, PlayScene) and drv.scene.cfg.n == n + 1

    drv.scene.debug_clear_level()                         # nivel 3 -> papa
    drv.run(60)
    drv.scene.debug_goto_exit()
    for _ in range(30 * 30):                              # hasta 30 s: texto, papa, muerte
        drv.run(1)
        if isinstance(drv.scene, GameOverScene):
            break
    assert isinstance(drv.scene, GameOverScene)

    for k in (pyxel.KEY_C, pyxel.KEY_L, pyxel.KEY_D):
        drv.press(k)
    drv.press(pyxel.KEY_RETURN, after=10)
    assert isinstance(drv.scene, HighscoresScene)
    from game.data import storage
    hs = storage.load_highscores(tmp_path)
    assert hs and hs[0]["name"] == "CLD" and hs[0]["score"] >= C.POINTS_REACH_BOSS
