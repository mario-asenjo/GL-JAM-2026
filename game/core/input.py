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


_DIR_KEYS = (((0, -1), UP), ((0, 1), DOWN), ((-1, 0), LEFT), ((1, 0), RIGHT))
_order: list[tuple[int, int]] = []   # direcciones mantenidas, la ultima pulsada al final


def move_dir() -> tuple[int, int] | None:
    """Direccion pedida este frame (la ultima tecla pulsada gana si hay varias)."""
    for d, keys in _DIR_KEYS:
        if held(keys):
            if d not in _order:
                _order.append(d)
        elif d in _order:
            _order.remove(d)
    return _order[-1] if _order else None


LETTER_KEYS = [(chr(k).upper(), k) for k in range(pyxel.KEY_A, pyxel.KEY_Z + 1)]
LETTER_KEYS += [(chr(k), k) for k in range(pyxel.KEY_0, pyxel.KEY_9 + 1)]
ERASE = (pyxel.KEY_BACKSPACE, pyxel.KEY_DELETE)
DEBUG_KEYS = (pyxel.KEY_F1, pyxel.KEY_F2, pyxel.KEY_F3)


def typed_char() -> str | None:
    """Letra o cifra pulsada este frame (para el nombre del highscore)."""
    return next((c for c, k in LETTER_KEYS if pyxel.btnp(k)), None)


def mouse() -> tuple[int, int]:
    return pyxel.mouse_x, pyxel.mouse_y


def clicked() -> bool:
    return pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT)
