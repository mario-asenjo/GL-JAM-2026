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

import pyxel

from game.core import input as I

ROW_H = 20
COL, COL_SEL, COL_DIM = 9, 12, 27


class Item:
    has_value = False

    def __init__(self, label: str, on_accept):
        self.label = label
        self.on_accept = on_accept

    def value(self) -> str:
        return ""

    def accept(self) -> None:
        self.on_accept()

    def change(self, d: int) -> bool:
        return False


class Toggle(Item):
    has_value = True

    def __init__(self, label, get, set_, on_txt="Sí", off_txt="No"):
        super().__init__(label, None)
        self.get, self.set, self.txt = get, set_, (off_txt, on_txt)

    def value(self):
        return self.txt[bool(self.get())]

    def accept(self):
        self.change(1)

    def change(self, d):
        self.set(not self.get())
        return True


class Slider(Item):
    has_value = True

    def __init__(self, label, get, set_, lo, hi, step, fmt=lambda v: f"{round(v * 100)}%"):
        super().__init__(label, None)
        self.get, self.set, self.lo, self.hi, self.step, self.fmt = get, set_, lo, hi, step, fmt

    def value(self):
        return self.fmt(self.get())

    def accept(self):
        if not self.change(1):
            self.set(self.lo)

    def change(self, d):
        v = round(min(self.hi, max(self.lo, self.get() + d * self.step)), 2)
        if v == self.get():
            return False
        self.set(v)
        return True


class Choice(Item):
    has_value = True

    def __init__(self, label, options, get, set_):
        """options: [(valor, texto), ...]"""
        super().__init__(label, None)
        self.options, self.get, self.set = options, get, set_

    def _i(self):
        return next((i for i, (v, _) in enumerate(self.options) if v == self.get()), 0)

    def value(self):
        return self.options[self._i()][1]

    def accept(self):
        self.change(1)

    def change(self, d):
        self.set(self.options[(self._i() + d) % len(self.options)][0])
        return True


class Menu:
    def __init__(self, items: list[Item], index: int = 0):
        self.items = items
        self.index = index
        self.rects: list[tuple[int, int, int, int]] = []
        self._mouse = I.mouse()
        self.t = 0

    def update(self, assets) -> None:
        self.t += 1
        n = len(self.items)
        if I.pressed(I.UP, 8, 3):
            self.index = (self.index - 1) % n
            assets.sfx("menu_move")
        if I.pressed(I.DOWN, 8, 3):
            self.index = (self.index + 1) % n
            assets.sfx("menu_move")
        it = self.items[self.index]
        for keys, d in ((I.LEFT, -1), (I.RIGHT, 1)):
            if I.pressed(keys, 8, 3) and it.change(d):
                assets.sfx("menu_move")
        # raton: solo cambia la seleccion si se mueve (no pelea con el teclado)
        m = I.mouse()
        hover = next((i for i, (x, y, w, h) in enumerate(self.rects) if x <= m[0] < x + w and y <= m[1] < y + h), None)
        if m != self._mouse and hover is not None and hover != self.index:
            self.index = hover
            assets.sfx("menu_move")
        self._mouse = m
        if I.pressed(I.ACCEPT) or (I.clicked() and hover is not None):
            it = self.items[self.index]
            if I.clicked() and it.has_value and isinstance(it, Slider):
                x, _, w, _ = self.rects[self.index]
                it.change(-1 if m[0] < x + w // 2 else 1)
            else:
                it.accept()
            assets.sfx("menu_select")

    def draw(self, assets, x: int, y: int) -> None:
        """x = centro horizontal, y = arriba. Con valores (ajustes): etiqueta a la izquierda y valor a la derecha."""
        self.rects = []
        cols = any(it.has_value for it in self.items)
        for i, it in enumerate(self.items):
            sel = i == self.index
            col = COL_SEL if sel else COL
            lw = assets.text_width(it.label, big=True)
            ly = y + i * ROW_H
            if cols and it.has_value:
                lx = x - 12 - lw
                self.rects.append((x - 150, ly - 3, 300, ROW_H))
            else:
                lx = x - lw // 2
                self.rects.append((lx - 20, ly - 3, lw + 40, ROW_H))
            if sel:
                assets.blt(lx - 16 - (self.t // 6) % 2, ly + 2, "ui_cursor")
            assets.text(lx, ly, it.label, col, big=True, border=1)
            if it.has_value:
                val = it.value()
                vx = x + 12
                if sel:
                    assets.blt(vx, ly + 2, "ui_arrow_l")
                    assets.blt(vx + 16 + assets.text_width(val, big=True) + 4, ly + 2, "ui_arrow_r")
                assets.text(vx + 14, ly, val, col if sel else COL_DIM, big=True, border=1)


class TextInput:
    def __init__(self, min_len: int, max_len: int):
        self.min_len, self.max_len = min_len, max_len
        self.text = ""
        self.t = 0

    @property
    def valid(self) -> bool:
        return self.min_len <= len(self.text) <= self.max_len

    def update(self, assets) -> None:
        self.t += 1
        c = I.typed_char()
        if c and len(self.text) < self.max_len:
            self.text += c
            assets.sfx("name_letter")
        if I.pressed(I.ERASE, 8, 2) and self.text:
            self.text = self.text[:-1]
            assets.sfx("menu_back")

    def draw(self, assets, x: int, y: int) -> None:
        """x = centro horizontal."""
        cw = 14
        x0 = x - self.max_len * cw // 2
        for i in range(self.max_len):
            cx = x0 + i * cw
            ch = self.text[i] if i < len(self.text) else ""
            under = 12 if i == len(self.text) and (self.t // 8) % 2 else (9 if i < self.min_len else 29)
            pyxel.rect(cx + 1, y + 16, cw - 4, 2, under)
            if ch:
                assets.text(cx + (cw - 2 - assets.text_width(ch, big=True)) // 2, y, ch, 31, big=True)


def draw_frame(assets, x: int, y: int, w: int, h: int) -> None:
    b, u, v, _, _ = assets.spr("ui_frame")
    pyxel.rect(x + 4, y + 4, w - 8, h - 8, pyxel.images[b].pget(u + 12, v + 12))
    for ex in range(x + 8, x + w - 8, 8):  # bordes de arriba y abajo
        cw = min(8, x + w - 8 - ex)
        pyxel.blt(ex, y, b, u + 8, v, cw, 8, 0)
        pyxel.blt(ex, y + h - 8, b, u + 8, v + 16, cw, 8, 0)
    for ey in range(y + 8, y + h - 8, 8):  # laterales
        ch = min(8, y + h - 8 - ey)
        pyxel.blt(x, ey, b, u, v + 8, 8, ch, 0)
        pyxel.blt(x + w - 8, ey, b, u + 16, v + 8, 8, ch, 0)
    for cx, cy, cu, cv in ((x, y, 0, 0), (x + w - 8, y, 16, 0), (x, y + h - 8, 0, 16), (x + w - 8, y + h - 8, 16, 16)):
        pyxel.blt(cx, cy, b, u + cu, v + cv, 8, 8, 0)


_title_cache: dict = {}


def big_text(assets, cx: int, y: int, s: str, col: int, scale: int = 2, border: int = 1) -> None:
    """Texto grande centrado en cx: se pinta una vez en una Image y se escala con blt."""
    key = (s, col, border)
    img = _title_cache.get(key)
    if img is None:
        w = assets.text_width(s, big=True) + 2
        img = pyxel.Image(w, 16)
        img.cls(0)
        for dx, dy in ((0, 1), (2, 1), (1, 0), (1, 2)):
            img.text(dx, dy, s, border, assets.font_big)
        img.text(1, 1, s, col, assets.font_big)
        _title_cache[key] = img
    w = img.width
    # blt escala alrededor del centro: se compensa para que (cx, y) sea el centro-arriba
    pyxel.blt(cx - w // 2, y + 8 * (scale - 1), img, 0, 0, w, 16, 0, scale=scale)
