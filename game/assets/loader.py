"""Ayudante minimo para usar los assets de Pac4Dead 67 desde pyxel.

    import pyxel
    from game.assets import Assets
    pyxel.init(512, 384, title="Pac4Dead 67", fps=30, quit_key=pyxel.KEY_NONE)
    A = Assets()                      # carga paleta, bancos, fuentes y audio
    A.blt(x, y, "player_r0")          # dibuja un sprite por nombre
    A.play_music("level1")            # canal 0 (PCM ogg en bucle)
    A.sfx("shoot_ak")                 # canales 1-3 (MML)
    A.text(x, y, "¿Pensabas que podías escapar de papá...?", 9, big=True)
"""
from __future__ import annotations

import json
from pathlib import Path

import pyxel

# carpeta de datos assets/ en la raiz del repo (o de _MEIPASS en el ejecutable / del .pyxapp)
ASSETS_DIR = Path(__file__).resolve().parents[2] / "assets"

MUSIC_CH = 0
SFX_CHANNELS = (1, 2, 3)
MUSIC_SLOT0 = 40          # sonidos 40..: pistas PCM
SFX_SLOT0 = 0             # sonidos 0..: efectos MML


class Assets:
    def __init__(self, root: Path = ASSETS_DIR, music_set: str = "original"):
        """music_set: "original" (pistas propias) o "cc0" (Juhani Junkala, OpenGameArt)."""
        self.root = root
        self.atlas = json.loads((root / "atlas.json").read_text())["sprites"]
        pyxel.load_pal(str(root / "palette.pyxpal"))
        pyxel.load(str(root / "pac4dead.pyxres"))
        self.font = pyxel.Font(str(root / "fonts" / "PixelMplus10-Regular.ttf"), 10)
        self.font_big = pyxel.Font(str(root / "fonts" / "PixelMplus12-Regular.ttf"), 12)
        audio = json.loads((root / "audio" / "audio.json").read_text(encoding="utf-8"))
        self.music_meta = dict(audio["music"])
        if music_set == "cc0":
            self.music_meta.update(audio.get("music_cc0", {}))
        self.music_slot = {}
        for i, (mid, m) in enumerate(self.music_meta.items()):
            slot = MUSIC_SLOT0 + i
            pyxel.sounds[slot].pcm(str(root / "audio" / m["file"]))
            self.music_slot[mid] = slot
        self.sfx_slot = {}
        for i, (sid, s) in enumerate(audio["sfx"].items()):
            pyxel.sounds[SFX_SLOT0 + i].mml(s["mml"])
            self.sfx_slot[sid] = SFX_SLOT0 + i
        self._next_sfx = 0
        self.current_music = None
        self.set_volume(music=0.6, sfx=0.5)

    # ---------------- graficos ----------------
    def spr(self, name: str):
        s = self.atlas[name]
        return s["bank"], s["u"], s["v"], s["w"], s["h"]

    def blt(self, x, y, name, flip_x=False, scale=1.0, rotate=0.0, colkey=0):
        b, u, v, w, h = self.spr(name)
        pyxel.blt(x, y, b, u, v, -w if flip_x else w, h, colkey, rotate=rotate, scale=scale)

    def text(self, x, y, s, col, big=False, border=None):
        f = self.font_big if big else self.font
        if border is not None:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                pyxel.text(x + dx, y + dy, s, border, f)
        pyxel.text(x, y, s, col, f)

    def text_width(self, s, big=False):
        return (self.font_big if big else self.font).text_width(s)

    # ---------------- audio ----------------
    def set_volume(self, music: float, sfx: float):
        """music/sfx en 0..1 (para la pantalla de ajustes)."""
        pyxel.channels[MUSIC_CH].gain = music * 0.5
        for ch in SFX_CHANNELS:
            pyxel.channels[ch].gain = sfx * 0.25

    def play_music(self, mid: str):
        if self.current_music == mid:
            return
        m = self.music_meta[mid]
        pyxel.play(MUSIC_CH, self.music_slot[mid], loop=m["loop"])
        self.current_music = mid

    def stop_music(self):
        pyxel.stop(MUSIC_CH)
        self.current_music = None

    def music_title(self) -> str:
        return self.music_meta[self.current_music]["title"] if self.current_music else ""

    def sfx(self, sid: str):
        ch = SFX_CHANNELS[self._next_sfx % len(SFX_CHANNELS)]
        self._next_sfx += 1
        pyxel.play(ch, self.sfx_slot[sid])
