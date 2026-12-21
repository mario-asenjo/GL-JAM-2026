"""Widgets de menu reutilizables (todas las escenas de menu se construyen con esto).

    Menu(items=[Item("Jugar", on_accept), Toggle("Pantalla completa", get, set),
                Slider("Volumen musica", get, set, 0, 1, 0.1), Choice("Filtro", opciones, get, set)])
    menu.update(); menu.draw(assets, x, y)
- W/S o raton para moverse, A/D para cambiar sliders/choices, Enter/clic para aceptar. Sonidos menu_move/menu_select.
- Cursor: ui_cursor; flechas ui_arrow_l/r en sliders y choices.
- draw_frame(assets, x, y, w, h): marco 9-slice con ui_frame (esquinas 8x8).
- TextInput: nombre para el highscore (A-Z, 0-9, Backspace, NAME_MIN..NAME_MAX) leyendo pyxel.btnp de
  KEY_A..KEY_Z y KEY_0..KEY_9 (no pyxel.input_text: los tests simulan teclas); se guarda en mayusculas;
  sonido name_letter.
"""
from __future__ import annotations


class Item:
    def __init__(self, label: str, on_accept):
        raise NotImplementedError


class Toggle(Item): ...


class Slider(Item): ...


class Choice(Item): ...


class Menu:
    def __init__(self, items: list[Item]):
        raise NotImplementedError

    def update(self, assets) -> None:
        raise NotImplementedError

    def draw(self, assets, x: int, y: int) -> None:
        raise NotImplementedError


class TextInput:
    def __init__(self, min_len: int, max_len: int):
        raise NotImplementedError

    def update(self, assets) -> None:
        raise NotImplementedError

    def draw(self, assets, x: int, y: int) -> None:
        raise NotImplementedError


def draw_frame(assets, x: int, y: int, w: int, h: int) -> None:
    raise NotImplementedError
