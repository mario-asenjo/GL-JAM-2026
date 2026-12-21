# /// script
# requires-python = ">=3.11"
# dependencies = ["pyxel>=3.0"]
# ///
"""Visor de assets de Pac4Dead 67 (no es el juego): ver sprites y escuchar musica/efectos.

    uv run tools/gallery.py
Controles: A/D cambia de pagina, W/S elige pista/efecto, ENTER reproduce, ESC sale.
"""
import sys
from pathlib import Path

import pyxel

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from assets.loader import Assets  # noqa: E402

PAGES = ["player", "player_ak", "player_glock", "player_bat", "ghost", "fruit|weapon|ammo|bullet|muzzle|bat_swing|hit|hud|ui",
         "lvl1", "lvl2", "lvl3", "boss|logo", "AUDIO"]


class Gallery:
    def __init__(self):
        pyxel.init(512, 384, title="Pac4Dead 67 - Galeria de assets", fps=30)
        self.A = Assets()
        self.page = 0
        self.sel = 0
        self.audio = [("music", k) for k in self.A.music_meta] + [("sfx", k) for k in self.A.sfx_slot]
        pyxel.run(self.update, self.draw)

    def names(self):
        pre = PAGES[self.page].split("|")
        out = []
        for n in self.A.atlas:
            if any(n.startswith(p) for p in pre):
                if PAGES[self.page] == "player" and n.startswith(("player_ak", "player_glock", "player_bat")):
                    continue
                out.append(n)
        return out

    def update(self):
        if pyxel.btnp(pyxel.KEY_D):
            self.page = (self.page + 1) % len(PAGES)
        if pyxel.btnp(pyxel.KEY_A):
            self.page = (self.page - 1) % len(PAGES)
        if PAGES[self.page] == "AUDIO":
            if pyxel.btnp(pyxel.KEY_S, 8, 3):
                self.sel = (self.sel + 1) % len(self.audio)
            if pyxel.btnp(pyxel.KEY_W, 8, 3):
                self.sel = (self.sel - 1) % len(self.audio)
            if pyxel.btnp(pyxel.KEY_RETURN):
                kind, key = self.audio[self.sel]
                if kind == "music":
                    self.A.current_music = None
                    self.A.play_music(key)
                else:
                    self.A.sfx(key)

    def draw(self):
        pyxel.cls(2)
        A = self.A
        A.text(8, 4, f"< A   {PAGES[self.page]}   D >   ({self.page + 1}/{len(PAGES)})", 9)
        if PAGES[self.page] == "AUDIO":
            for i, (kind, key) in enumerate(self.audio):
                y = 24 + (i % 34) * 10
                x = 8 + (i // 34) * 250
                title = A.music_meta[key]["title"] if kind == "music" else key
                A.text(x, y, ("> " if i == self.sel else "  ") + f"[{kind}] {title}", 7 if i == self.sel else 10)
            return
        x, y, rowh = 8, 24, 0
        frame = (pyxel.frame_count // 6)
        for n in self.names():
            b, u, v, w, h = A.spr(n)
            sc = 2 if w <= 16 else 1 if w > 64 else 2
            if x + w * sc + 4 > 512:
                x, y = 8, y + rowh + 4
                rowh = 0
            pyxel.blt(x + w * (sc - 1) / 2, y + h * (sc - 1) / 2, b, u, v, w, h, 0, scale=sc)
            x += w * sc + 4
            rowh = max(rowh, h * sc)
        A.text(8, 372, f"{len(self.names())} sprites  |  frame {frame % 3}", 11)


if __name__ == "__main__":
    Gallery()
