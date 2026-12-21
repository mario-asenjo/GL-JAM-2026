"""Mapeo de controles del GDD. Todo el juego lee la entrada SOLO por aqui (los tests la simulan
con pyxel.set_btn).

    WASD mover · Enter o clic izquierdo atacar · E usar fruta · Q cambiar fruta · ESC pausa/atras
    En menus: W/S o flechas mover, A/D cambiar valor, Enter o clic aceptar, ESC atras.
"""
from __future__ import annotations

import pyxel

UP = (pyxel.KEY_W, pyxel.KEY_UP)
DOWN = (pyxel.KEY_S, pyxel.KEY_DOWN)
LEFT = (pyxel.KEY_A, pyxel.KEY_LEFT)
RIGHT = (pyxel.KEY_D, pyxel.KEY_RIGHT)
ATTACK = (pyxel.KEY_RETURN, pyxel.KEY_KP_ENTER, pyxel.MOUSE_BUTTON_LEFT)
USE_FRUIT = (pyxel.KEY_E,)
NEXT_FRUIT = (pyxel.KEY_Q,)
BACK = (pyxel.KEY_ESCAPE,)
ACCEPT = (pyxel.KEY_RETURN, pyxel.KEY_KP_ENTER, pyxel.KEY_SPACE)


def held(keys) -> bool:
    return any(pyxel.btn(k) for k in keys)


def pressed(keys, hold: int = 0, repeat: int = 0) -> bool:
    return any(pyxel.btnp(k, hold, repeat) for k in keys)


def move_dir() -> tuple[int, int] | None:
    """Direccion pedida este frame (la ultima tecla pulsada gana si hay varias)."""
    raise NotImplementedError
