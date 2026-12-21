# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=10", "numpy>=1.26"]
# ///
"""Generador de assets originales de Pac4Dead 67.

Todo el pixel art se define aqui (ASCII + dibujo procedural) para que sea
100% original, reproducible y facil de retocar por cualquiera del equipo.

    uv run tools/build_assets.py           # regenera PNGs, hojas y atlas.json
    uv run tools/build_pyxres.py           # (requiere pyxel) empaqueta .pyxres

Salida:
    assets/png/<categoria>/<nombre>.png   sprites sueltos (indices de la paleta)
    assets/sheets/bank{0,1,2}.png         hojas 256x256 listas para pyxel
    assets/atlas.json                     nombre -> {bank, u, v, w, h}
    assets/palette.pyxpal                 paleta para pyxel.load_pal()
    assets/preview/*.png                  hojas de contacto ampliadas
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

# --------------------------------------------------------------------------
# Paleta "arcade podrido" (32 colores). El 0 es SIEMPRE transparente (colkey).
# --------------------------------------------------------------------------
PALETTE = [
    0x000000,  # 0  transparente / negro puro
    0x14121E,  # 1  negro azulado (contornos, fondo)
    0x2B2F3A,  # 2  gris muy oscuro
    0x3A2440,  # 3  purpura muy oscuro
    0x5D275D,  # 4  purpura
    0x1F4E3D,  # 5  verde podrido oscuro
    0x38763A,  # 6  verde podrido
    0x7FB239,  # 7  lima enfermizo (baba)
    0xC4D94A,  # 8  amarillo verdoso
    0xF4F0D8,  # 9  hueso
    0xA7A58B,  # 10 gris sucio
    0x6B6A5A,  # 11 gris oscuro sucio
    0xE8C547,  # 12 amarillo pac (sucio)
    0xB38B2A,  # 13 amarillo sombra
    0x6B4A1F,  # 14 marron
    0x3D2A14,  # 15 marron oscuro
    0xB13E53,  # 16 rojo sangre
    0x6E1F2E,  # 17 sangre oscura
    0xEF7D57,  # 18 naranja
    0xFFCD75,  # 19 melocoton / brillo amarillo
    0x41A6F6,  # 20 azul escudo
    0x3B5DC9,  # 21 azul medio
    0x29366F,  # 22 azul oscuro
    0x73EFF7,  # 23 cian
    0xFF77A8,  # 24 rosa
    0x9B4FC8,  # 25 violeta
    0x257179,  # 26 verde azulado
    0x94B0C2,  # 27 metal claro
    0x566C86,  # 28 acero
    0x333C57,  # 29 acero oscuro
    0xFF004D,  # 30 rojo alarma
    0xFFFFFF,  # 31 blanco
]
NCOL = len(PALETTE)
RGB = np.array([[(c >> 16) & 255, (c >> 8) & 255, c & 255] for c in PALETTE], dtype=np.uint8)

ATLAS: dict[str, dict] = {}
SPRITES: dict[str, np.ndarray] = {}   # nombre -> array de indices


def blank(w=16, h=16):
    return np.zeros((h, w), dtype=np.uint8)


def from_ascii(rows: list[str], cmap: dict[str, int]) -> np.ndarray:
    h = len(rows)
    w = max(len(r) for r in rows)
    a = blank(w, h)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in (".", " "):
                continue
            a[y, x] = cmap[ch]
    return a


def recolor(a: np.ndarray, mapping: dict[int, int]) -> np.ndarray:
    b = a.copy()
    for s, d in mapping.items():
        b[a == s] = d
    return b


def outline(a: np.ndarray, col=1, diagonal=False) -> np.ndarray:
    """Anade contorno de 1px en el exterior (solo en pixeles transparentes)."""
    h, w = a.shape
    b = a.copy()
    offs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if diagonal:
        offs += [(-1, -1), (1, 1), (-1, 1), (1, -1)]
    for y in range(h):
        for x in range(w):
            if a[y, x]:
                continue
            for dx, dy in offs:
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < h and a[yy, xx] not in (0, col):
                    b[y, x] = col
                    break
    return b


def paste(dst: np.ndarray, src: np.ndarray, x: int, y: int):
    h, w = src.shape
    H, W = dst.shape
    for yy in range(h):
        for xx in range(w):
            c = src[yy, xx]
            if c and 0 <= x + xx < W and 0 <= y + yy < H:
                dst[y + yy, x + xx] = c


def reg(name: str, a: np.ndarray):
    SPRITES[name] = a


def rng(seed):
    return np.random.default_rng(seed)


# --------------------------------------------------------------------------
# JUGADOR: pac zombificado (mirando a la derecha, se rota para el resto)
# --------------------------------------------------------------------------
def pac_body(open_deg: float, cx=7.5, cy=7.5, r=7.3, eye=True) -> np.ndarray:
    a = blank()
    half = open_deg / 2
    for y in range(16):
        for x in range(16):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            if d > r:
                continue
            ang = math.degrees(math.atan2(dy, dx))
            if open_deg > 0 and abs(ang) < half and d > 0.8:
                continue
            col = 12
            if dx + dy > 6.5:
                col = 13          # sombra abajo-derecha
            elif dx + dy < -7.5 and d > r - 2.2:
                col = 19          # brillo arriba-izquierda
            a[y, x] = col
    # labios / dientes en el borde de la boca
    if open_deg > 0:
        for y in range(16):
            for x in range(16):
                if a[y, x] == 0:
                    continue
                dx, dy = x - cx, y - cy
                ang = math.degrees(math.atan2(dy, dx))
                if half <= abs(ang) < half + 13 and math.hypot(dx, dy) > 2.5:
                    a[y, x] = 9 if (x + y) % 2 == 0 else 17
    # podredumbre: manchas verdes y una herida con hueso
    for (x, y, c) in [(3, 9, 6), (4, 10, 6), (3, 10, 5), (5, 12, 6), (6, 12, 5),
                      (10, 13, 6), (2, 6, 6), (11, 2, 6), (12, 3, 5)]:
        if a[y, x]:
            a[y, x] = c
    for (x, y, c) in [(7, 11, 17), (8, 11, 16), (8, 12, 9), (7, 12, 16), (9, 12, 17)]:
        if a[y, x]:
            a[y, x] = c
    # puntos de sutura (cicatriz en la frente)
    for (x, y) in [(4, 2), (5, 3), (6, 4)]:
        if a[y, x]:
            a[y, x] = 15
    for (x, y) in [(3, 3), (5, 2), (4, 4), (6, 3), (5, 5), (7, 4)]:
        if a[y, x] and a[y, x] != 15:
            a[y, x] = 14
    if eye:
        # ojo muerto lechoso con pupila roja
        for (x, y, c) in [(8, 3, 1), (9, 3, 1), (8, 4, 9), (9, 4, 30), (10, 4, 1), (8, 5, 1), (9, 5, 1), (7, 4, 1)]:
            if a[y, x]:
                a[y, x] = c
    # baba verde cayendo del labio inferior
    if open_deg > 0:
        lip = [(x, y) for y in range(8, 16) for x in range(8, 16) if a[y, x] in (9, 17)]
        if lip:
            lx, ly = min(lip, key=lambda p: (p[0] - 11) ** 2 + (p[1] - 10) ** 2)
            for k, c in enumerate([7, 7, 6]):
                if ly + 1 + k < 16 and a[ly + 1 + k, lx] == 0:
                    a[ly + 1 + k, lx] = c
    return a


def dirs4(right: np.ndarray) -> dict[str, np.ndarray]:
    return {
        "r": right,
        "l": np.fliplr(right),
        "u": np.rot90(right, 1),
        "d": np.flipud(np.rot90(right, 1)),
    }


BLUE_MAP = {12: 20, 13: 21, 19: 23, 6: 26, 5: 22, 14: 22, 15: 1}

# armas que el pac lleva mordidas (mirando a la derecha)
W_AK_HELD = from_ascii([
    "..........s..s",
    "ww...SSSSSSSSS",
    "wwwSSSSSSkwww.",
    ".wwSSkSSS.....",
    "....w.MM......",
    "......MM......",
    ".......M......",
], {"S": 28, "s": 27, "k": 1, "w": 14, "M": 29})
W_GLOCK_HELD = from_ascii([
    "SSSSSSs",
    "SSSSSSS",
    "kkk.k..",
    "kk.....",
    "kk.....",
], {"S": 28, "s": 27, "k": 29})
W_BAT_HELD = from_ascii([
    "........ww",
    ".......wWw",
    "......wWw.",
    ".....wWw..",
    "....wWw...",
    "...wWw....",
    "..tt......",
    ".tt.......",
], {"w": 14, "W": 19, "t": 10})


def player_sprites():
    frames_open = [70, 35, 4]
    for fi, deg in enumerate(frames_open):
        base = outline(pac_body(deg), 1)
        for skin, m in (("", None), ("_blue", BLUE_MAP)):
            img = recolor(base, m) if m else base
            for dname, arr in dirs4(img).items():
                reg(f"player{skin}_{dname}{fi}", arr)
    # con armas: pac mas pequeno que muerde el arma
    held = {
        "ak": (W_AK_HELD, 4, 5, 30),
        "glock": (W_GLOCK_HELD, 9, 6, 30),
        "bat": (W_BAT_HELD, 7, 0, 30),
    }
    for wname, (warr, wx, wy, deg) in held.items():
        for fi, d2 in enumerate([deg, deg - 10, deg + 8]):
            body = pac_body(d2, cx=6.5, cy=8.5, r=6.4)
            body = outline(body, 1)
            spr = body.copy()
            shift = [0, 1, 0][fi] if wname != "bat" else 0
            wa = warr
            if wname == "bat":
                wa = warr  # el bate se balancea un poco en el frame 2
                if fi == 2:
                    wa = np.roll(warr, 1, axis=1)
            paste(spr, outline(wa, 1) if wname != "bat" else outline(wa, 1), wx + shift - (2 if wname == "ak" else 0), wy)
            for skin, m in (("", None), ("_blue", BLUE_MAP)):
                img = recolor(spr, m) if m else spr
                for dname, arr in dirs4(img).items():
                    reg(f"player_{wname}{skin}_{dname}{fi}", arr)
    # muerte: la boca se abre hasta desaparecer + charco
    for i, deg in enumerate([90, 160, 230, 300, 350]):
        reg(f"player_death{i}", outline(pac_body(deg, eye=(deg < 250)), 1))
    splat = blank()
    r = rng(7)
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, (y - 11) * 1.8)
            if d < 6.5 + r.random() * 1.2:
                splat[y, x] = 17 if d > 4 else 16
    for (x, y) in [(5, 10), (9, 11), (7, 12)]:
        splat[y, x] = 9
    for (x, y) in [(6, 9), (10, 10)]:
        splat[y, x] = 12
    reg("player_death5", splat)


# --------------------------------------------------------------------------
# ENEMIGOS: fantasmas zombificados (8 colores, 2 frames, 4 miradas)
# --------------------------------------------------------------------------
GHOST_A = [
    "......BBBB......",
    "....BBBBBBBB....",
    "...BBBBBBBBBB...",
    "..BBBBBBBBBBRB..",
    "..BBBBBBBBBBBB..",
    ".BBBBBBBBBBBBBB.",
    ".BBBBBBBBBBBBBB.",
    ".BBBBBBBBBBBBBB.",
    ".BBBBBBBBBBBBBBs",
    ".BBBBBBBBBBBBBBs",
    ".BBBBBBBBBBBBBBs",
    ".BBBBBBBBBBBBBBs",
    ".BBBBBBBBBBBBBBs",
    ".BBsBBBBBsBBBBs.",
    ".Bs.sBBs..BBs.s.",
    ".s...ss....s....",
]
GHOST_B = GHOST_A[:13] + [
    ".BBBBsBBBBsBBBs.",
    "..sBB.sBBs.sBs..",
    "...s...ss...s...",
]

GHOST_COLORS = {
    # nombre: (cuerpo, sombra)
    "red": (16, 17),
    "pink": (24, 4),
    "cyan": (23, 26),
    "orange": (18, 14),
    "lime": (7, 6),
    "purple": (25, 3),
    "blue": (21, 22),
    "bone": (10, 11),
}


def ghost(frame: int, look: str, body: int, shade: int) -> np.ndarray:
    rows = GHOST_A if frame == 0 else GHOST_B
    a = from_ascii(rows, {"B": 2, "s": 3, "R": 5})
    # sombreado lateral derecho e inferior
    for y in range(16):
        for x in range(16):
            if a[y, x] == 2 and (x >= 13 or y >= 12):
                a[y, x] = 3
    # mancha de podredumbre (hueco con costillas)
    for (x, y, c) in [(3, 9, 1), (4, 9, 9), (5, 9, 1), (3, 10, 9), (4, 10, 1), (5, 10, 9), (3, 11, 1), (4, 11, 9), (5, 11, 1)]:
        a[y, x] = c
    for (x, y) in [(11, 3), (12, 4), (12, 3)]:
        a[y, x] = 6
    # ojos: izquierdo sano (blanco+pupila), derecho cuenca vacia con brillo
    dx, dy = {"r": (1, 0), "l": (-1, 0), "u": (0, -1), "d": (0, 1)}[look]
    for (x, y) in [(3, 4), (4, 4), (5, 4), (3, 5), (4, 5), (5, 5), (3, 6), (4, 6), (5, 6), (4, 3)]:
        a[y, x] = 9
    px, py = 4 + dx, 5 + dy
    a[py, px] = 30
    for (x, y) in [(9, 4), (10, 4), (11, 4), (9, 5), (10, 5), (11, 5), (9, 6), (10, 6), (11, 6), (10, 3)]:
        a[y, x] = 1
    a[5 + dy, 10 + dx] = 7
    # boca dentada
    for x in range(6, 12):
        a[8, x] = 1
        a[9, x] = 9 if x % 2 == 0 else 1
    a[10, 7] = 1
    a[10, 9] = 7  # babilla
    a[11, 9] = 7
    a = recolor(a, {2: body, 3: shade})
    return outline(a, 1)


def enemy_sprites():
    for cname, (b, s) in GHOST_COLORS.items():
        for f in range(2):
            for look in "rlud":
                reg(f"ghost_{cname}_{look}{f}", ghost(f, look, b, s))
    # muerte: explosion de ectoplasma (4 frames, se tine con pal())
    r = rng(3)
    for i in range(4):
        a = blank()
        rad = 2 + i * 2.2
        for k in range(26):
            ang = r.random() * math.tau
            dd = rad * (0.6 + r.random() * 0.5)
            x = int(round(7.5 + math.cos(ang) * dd))
            y = int(round(7.5 + math.sin(ang) * dd))
            if 0 <= x < 16 and 0 <= y < 16:
                a[y, x] = [7, 6, 9, 16][k % 4] if i < 3 else [6, 5][k % 2]
        if i == 0:
            for y in range(5, 11):
                for x in range(5, 11):
                    if math.hypot(x - 7.5, y - 7.5) < 3:
                        a[y, x] = 31
        reg(f"ghost_death{i}", a)
    # golpe (flash blanco) se hace en codigo con pal(); dejamos un "hit spark"
    reg("hit_spark", from_ascii([
        "................",
        ".......W........",
        ".......W........",
        "...W...W...W....",
        "....W..Y..W.....",
        ".....WYYYW......",
        "..WWWYYRYYWWW...",
        ".....WYYYW......",
        "....W..Y..W.....",
        "...W...W...W....",
        ".......W........",
        ".......W........",
    ], {"W": 31, "Y": 19, "R": 30}))


# --------------------------------------------------------------------------
# OBJETOS: frutas, armas, municion
# --------------------------------------------------------------------------
def item_sprites():
    # Platalinterna: medio platano + medio rayo
    plat = from_ascii([
        "................",
        "..........kkkk..",
        ".k.......kLWLk..",
        "kbk.....kLWLk...",
        "kYk....kLWLk....",
        "kYyk..kLWWLkkk..",
        "kYYyk.kLWWWWLk..",
        "kYYYyk.kkLWLk...",
        ".kYYYykkLWLk....",
        ".kYYYYykWLk.....",
        "..kYYYYyLk......",
        "..kyYYYYyk......",
        "...kyyYYyk......",
        "....kkyyk.......",
        "......kk........",
        "................",
    ], {"k": 1, "b": 14, "Y": 12, "y": 13, "L": 23, "W": 31})
    reg("fruit_platalinterna", plat)

    # Framvida: corazon de frambuesa pinchado en un palito
    fv = blank()
    for y in range(16):
        for x in range(16):
            u = (x - 7.5) / 6.6
            v = -(y - 6.2) / 6.0
            if (u * u + v * v - 1) ** 3 - u * u * v ** 3 <= 0 and y < 13:
                c = 16
                if (x % 2 == 0) and (y % 2 == 0):
                    c = 24
                elif (x + y) % 4 == 1:
                    c = 17
                fv[y, x] = c
    for (x, y) in [(5, 3), (4, 4)]:
        fv[y, x] = 31
    fv = outline(fv, 1)
    for (x, y, c) in [(7, 1, 6), (8, 1, 7), (6, 0, 7), (9, 0, 6), (7, 0, 6)]:
        fv[y, x] = c
    for y in range(12, 16):
        fv[y, 7] = 19 if y < 15 else 14
        fv[y, 8] = 14
    reg("fruit_framvida", fv)

    # Nuezcoraza: nuez azul
    nz = blank()
    r = rng(11)
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) / 6.2) ** 2 + ((y - 8.0) / 6.8) ** 2
            if d <= 1:
                c = 21
                if x < 6 and y < 7:
                    c = 20
                if d > 0.75 and (x > 8 or y > 10):
                    c = 22
                nz[y, x] = c
    for y in range(2, 15):  # costura central
        if nz[y, 7]:
            nz[y, 7] = 22
        if nz[y, 8] and y % 3 == 0:
            nz[y, 8] = 23
    for k in range(16):  # arrugas
        x = int(r.integers(3, 13))
        y = int(r.integers(3, 13))
        if nz[y, x] in (20, 21) and x != 7:
            nz[y, x] = 22
            if x + 1 < 16 and nz[y + 1, x + 1] in (20, 21):
                nz[y + 1, x + 1] = 22
    nz[4, 4] = 31
    nz[4, 5] = 23
    reg("fruit_nuezcoraza", outline(nz, 1))

    # Armas (iconos de suelo / HUD), mirando a la derecha
    reg("weapon_ak", outline(from_ascii([
        "................",
        "................",
        "................",
        "................",
        "..........s...s.",
        "ww...SSSSSSSSSSS",
        "wwwwSSSSSSkwwww.",
        "wwwwSSkSSSSwww..",
        ".www..wSS.MM....",
        "......ww..MM....",
        "......ww...MM...",
        "............M...",
        "................",
        "................",
        "................",
        "................",
    ], {"S": 28, "s": 27, "k": 1, "w": 14, "M": 29}), 1))
    reg("weapon_glock", outline(from_ascii([
        "................",
        "................",
        "................",
        "................",
        "....SSSSSSSSSs..",
        "....SSSSSSSSSS..",
        "....ssssssssss..",
        "....kkk.k.k.....",
        "....kkk..k......",
        "...kkkk.........",
        "...kkk..........",
        "...kkk..........",
        "................",
        "................",
        "................",
        "................",
    ], {"S": 28, "s": 27, "k": 29}), 1))
    bat = blank()
    for t in range(14):
        x = 1 + t
        y = 14 - t
        th = 0 if t < 4 else (1 if t < 9 else 2)
        for o in range(-th, th + 1):
            yy = y + o
            if 0 <= yy < 16:
                c = 10 if t < 4 else (14 if o == th else 19 if o == -th else 13)
                bat[yy, x] = c
    for (x, y) in [(11, 2), (13, 3), (12, 5)]:  # clavos
        bat[y, x] = 27
    for (x, y) in [(12, 4), (13, 2), (11, 3)]:  # sangre
        bat[y, x] = 16
    reg("weapon_bat", outline(bat, 1))

    reg("ammo_pack", outline(from_ascii([
        "................",
        "................",
        "................",
        "....Y.Y.Y.Y.....",
        "...YyYyYyYyY....",
        "...yyyyyyyyy....",
        "..GGGGGGGGGGGG..",
        "..GgggggggggGG..",
        "..GgWWgWWgWWgG..",
        "..GgWgWgWgWWgG..",
        "..GggggggggggG..",
        "..GGGGGGGGGGGG..",
        "................",
        "................",
        "................",
        "................",
    ], {"Y": 19, "y": 13, "G": 6, "g": 5, "W": 9}), 1))

    # Proyectiles y efectos 8x8
    reg("bullet_h", from_ascii([
        "........",
        "........",
        "........",
        ".oyYWW..",
        ".oyYWW..",
        "........",
        "........",
        "........",
    ], {"o": 18, "y": 13, "Y": 19, "W": 31}))
    reg("bullet_v", np.rot90(SPRITES["bullet_h"], 1).copy())
    reg("muzzle_flash", from_ascii([
        "..W.....",
        "...WY.W.",
        ".WYYYYW.",
        "WYYOOYYW",
        ".WYYYYW.",
        "...WY.W.",
        "..W.....",
        "........",
    ], {"W": 31, "Y": 19, "O": 18}))
    # arco del batazo (3 frames 16x16, hacia la derecha)
    for i in range(3):
        a = blank()
        start, end = -80 + i * 40, -20 + i * 40
        for y in range(16):
            for x in range(16):
                d = math.hypot(x - 4, y - 8)
                ang = math.degrees(math.atan2(y - 8, x - 4))
                if 9 <= d <= 11.5 and start <= ang <= end:
                    a[y, x] = 31 if d > 10.3 else 27
        reg(f"bat_swing{i}", a)


# --------------------------------------------------------------------------
# HUD / UI (8x8)
# --------------------------------------------------------------------------
def hud_sprites():
    heart = [
        ".RR.RR..",
        "RWRRRRR.",
        "RRRRRRR.",
        "RRRRRRr.",
        ".RRRRr..",
        "..RRr...",
        "...r....",
        "........",
    ]
    reg("hud_heart", outline(from_ascii(heart, {"R": 16, "r": 17, "W": 24}), 1))
    reg("hud_heart_empty", from_ascii([
        ".kk.kk..",
        "k22k22k.",
        "k22222k.",
        "k22222k.",
        ".k222k..",
        "..k2k...",
        "...k....",
        "........",
    ], {"k": 11, "2": 2}))
    reg("hud_heart_rotten", outline(from_ascii(heart, {"R": 6, "r": 5, "W": 7}), 1))
    reg("hud_shield", outline(from_ascii([
        "BBBBBBB.",
        "BcBBBbB.",
        "BcBBBbB.",
        "BBBBBbB.",
        ".BBBbB..",
        "..BbB...",
        "...B....",
        "........",
    ], {"B": 21, "b": 22, "c": 23}), 1))
    reg("hud_bullet", from_ascii([
        "...Y....",
        "..YYy...",
        "..YYy...",
        "..ooo...",
        "..ooo...",
        "..ooo...",
        "..OOO...",
        "........",
    ], {"Y": 19, "y": 13, "o": 13, "O": 14}))
    reg("hud_skull", from_ascii([
        ".WWWWW..",
        "WWWWWWW.",
        "WkkWkkW.",
        "WkRWkRW.",
        "WWWkWWW.",
        ".WWWWW..",
        ".W.W.W..",
        "........",
    ], {"W": 9, "k": 1, "R": 30}))
    reg("hud_note", from_ascii([
        "...LLLL.",
        "...L..L.",
        "...L..L.",
        "...L..L.",
        ".LLL.LL.",
        "LLLLLLL.",
        ".LL.LL..",
        "........",
    ], {"L": 7}))
    reg("ui_cursor", outline(pac_body(70)[::2, ::2][:8, :8].copy(), 1))
    reg("ui_arrow_l", from_ascii([
        "....Y...",
        "...YY...",
        "..YYY...",
        ".YYYY...",
        "..YYY...",
        "...YY...",
        "....Y...",
        "........",
    ], {"Y": 7}))
    reg("ui_arrow_r", np.fliplr(SPRITES["ui_arrow_l"]).copy())
    reg("ui_crosshair", from_ascii([
        "...R....",
        "...R....",
        "........",
        "RR.W.RR.",
        "........",
        "...R....",
        "...R....",
        "........",
    ], {"R": 30, "W": 31}))
    # marco 9-slice 24x24 (esquinas 8x8) con baba
    fr = blank(24, 24)
    for y in range(24):
        for x in range(24):
            edge = min(x, y, 23 - x, 23 - y)
            if edge == 0:
                fr[y, x] = 1
            elif edge == 1:
                fr[y, x] = 6
            elif edge == 2:
                fr[y, x] = 5
            else:
                fr[y, x] = 2
    for (x, y) in [(5, 2), (5, 3), (5, 4), (14, 2), (14, 3), (19, 2), (19, 3), (19, 4), (19, 5)]:
        fr[y, x] = 7
    reg("ui_frame", fr)


# --------------------------------------------------------------------------
# TILES por nivel (16x16): suelo x3, muro, muro frontal, salida, puerta, decorados
# --------------------------------------------------------------------------
THEMES = {
    # nivel 1: laberinto arcade neon... podrido
    "lvl1": dict(floor=(1, 2, 22), wall=(22, 21, 20), slime=(7, 6)),
    # nivel 2: cementerio gotico (caballeros y demonios)
    "lvl2": dict(floor=(15, 14, 5), wall=(29, 28, 27), slime=(6, 5)),
    # nivel 3: ciudad en ruinas (calle de lucha / policia robot)
    "lvl3": dict(floor=(2, 29, 11), wall=(17, 16, 11), slime=(7, 26)),
}


def tiles_for(theme: str, seed: int):
    t = THEMES[theme]
    r = rng(seed)
    f0, f1, f2 = t["floor"]
    w0, w1, w2 = t["wall"]
    s0, s1 = t["slime"]
    # suelos
    for i in range(3):
        a = np.full((16, 16), f0, dtype=np.uint8)
        if theme == "lvl1":
            a[0, :] = f1
            a[:, 0] = f1
            for _ in range(3 + i * 2):
                a[r.integers(1, 16), r.integers(1, 16)] = f2
            if i == 2:
                for (x, y) in [(7, 7), (8, 7), (7, 8), (8, 8)]:
                    a[y, x] = 11  # "pastilla" vieja apagada
        elif theme == "lvl2":
            for _ in range(28):
                a[r.integers(0, 16), r.integers(0, 16)] = f1
            for _ in range(4 + i * 3):
                x, y = r.integers(0, 15), r.integers(1, 16)
                a[y, x] = f2
                a[y - 1, x] = 6
        else:
            for _ in range(30):
                a[r.integers(0, 16), r.integers(0, 16)] = f1
            if i >= 1:
                x, y = 2, int(r.integers(3, 12))
                while x < 15:
                    a[y, x] = 1
                    x += 1
                    y = int(np.clip(y + r.integers(-1, 2), 1, 14))
            if i == 2:
                for y in range(16):
                    a[y, 15] = 8 if y % 4 < 2 else f0  # linea de carril
        reg(f"{theme}_floor{i}", a)

    # muro (vista superior / relleno)
    a = np.full((16, 16), w0, dtype=np.uint8)
    if theme == "lvl1":
        a[1:15, 1:15] = 1
        a[2:14, 2:14] = w0
        a[1, 1:15] = w2
        a[1:15, 1] = w2
        a[14, 1:15] = w1
        a[1:15, 14] = w1
    elif theme == "lvl2":
        for y in range(16):
            for x in range(16):
                row = y // 4
                off = 4 if row % 2 else 0
                if y % 4 == 3 or (x + off) % 8 == 7:
                    a[y, x] = 1
                elif y % 4 == 0:
                    a[y, x] = w2
                else:
                    a[y, x] = w1
    else:
        for y in range(16):
            for x in range(16):
                row = y // 3
                off = 3 if row % 2 else 0
                if y % 3 == 2 or (x + off) % 6 == 5:
                    a[y, x] = w2
                else:
                    a[y, x] = w1 if (x * 7 + y * 3) % 13 else w0
    for _ in range(5):  # moho / baba
        x, y = r.integers(0, 16), r.integers(0, 16)
        a[y, x] = s0
        if y + 1 < 16:
            a[y + 1, x] = s1
    reg(f"{theme}_wall", a)

    # muro con cara frontal (cuando debajo hay suelo): pseudo-3D + goteo
    b = a.copy()
    face = {"lvl1": (21, 22), "lvl2": (28, 29), "lvl3": (16, 17)}[theme]
    for y in range(10, 16):
        for x in range(16):
            b[y, x] = face[1] if (y == 15 or x % 5 == 0) else face[0]
    b[10, :] = 1
    for x in range(1, 16, 4):  # chorretones
        ln = int(r.integers(1, 5))
        for k in range(ln):
            b[10 + k, x] = s0 if k < ln - 1 else s1
    if theme == "lvl3":
        for (x, y, c) in [(3, 12, 24), (4, 12, 24), (5, 13, 24), (9, 12, 7), (10, 13, 7), (11, 12, 7)]:
            b[y, x] = c  # grafiti
    reg(f"{theme}_wall_front", b)

    # salida cerrada (marca sutil en el muro) y abriendose (3 frames) y abierta
    c = a.copy()
    for (x, y) in [(5, 4), (6, 5), (7, 6), (8, 6), (9, 7), (10, 9), (9, 10)]:
        c[y, x] = 1
    reg(f"{theme}_exit_hint", c)
    for i in range(3):
        d = a.copy()
        rr = 2 + i * 2.5
        for y in range(16):
            for x in range(16):
                if math.hypot(x - 7.5, y - 7.5) < rr + r.random():
                    d[y, x] = 1
        for _ in range(6 + i * 4):
            d[r.integers(0, 16), r.integers(0, 16)] = 11
        reg(f"{theme}_exit_open{i}", d)
    e = np.full((16, 16), 1, dtype=np.uint8)
    for y in range(16):
        for x in range(16):
            ring = min(x, y, 15 - x, 15 - y)
            if ring == 0:
                e[y, x] = 7
            elif ring == 1:
                e[y, x] = 6
            elif ring == 2:
                e[y, x] = 5
    for k, y in enumerate(range(4, 13, 3)):  # flecha / escalera
        e[y, 5 + k: 11 - k] = 8
    reg(f"{theme}_exit", e)

    # puerta que se cierra (nivel final) : rejas
    g = a.copy()
    for x in range(1, 16, 3):
        g[:, x] = 27
        g[:, x + 1 if x + 1 < 16 else x] = 28
    g[2, :] = 29
    g[13, :] = 29
    reg(f"{theme}_gate", g)

    # decorados (transparentes, se pintan encima del suelo)
    if theme == "lvl1":
        decos = {
            "deco0": ["................", "................", ".....kkkk.......", "....k9999k......",
                      "....k9k9k9k.....", "....k99999k.....", ".....k9k9k......", "..9.........9...",
                      "...9.......9....", "....9.....9.....", ".....99999......"],
            "deco1": ["................", "....RRR.........", "...RRRRRR.......", "..RRRrRRRR......",
                      "...RRRRrR.......", ".....RRR........"],
            "deco2": ["..........kk....", ".........kGGk...", "........kGGGGk..", "........kGkGkGk.",
                      "........kGGGGGk.", "........kGkGkGk.", ".........k.k.k.."],
        }
        cm = {"9": 9, "R": 16, "r": 17, "G": 11, "k": 1}
    elif theme == "lvl2":
        decos = {
            "deco0": ["....kkkkk.......", "...kSSSSSk......", "...kSkSkSk......", "...kSSSSSk......",
                      "...kSkkkSk......", "...kSSSSSk......", "...kSSSSSk......", "..kkkkkkkkk.....", "..GGgGGgGG......"],
            "deco1": ["......kk........", "......kSk.......", "....kkkSkkk.....", "....kSSSSSk.....",
                      "....kkkSkkk.....", "......kSk.......", "......kSk.......", "......kSk.......", ".....GgGgG......"],
            "deco2": ["................", "................", ".....WWW........", "....WkWkW.......",
                      "....WWWWW.......", ".....W.W........", "..........B.B...", "...........B...."],
        }
        cm = {"k": 1, "S": 27, "G": 6, "g": 5, "W": 9, "B": 10}
    else:
        decos = {
            "deco0": ["................", "....kkkkkk......", "...k232323k.....", "...k323232k.....",
                      "...k232323k.....", "....kkkkkk......"],
            "deco1": ["................", "................", ".....ppp........", "....pPPPp.......",
                      "....pPPPp...pp..", ".....ppp...pPPp.", "............pp.."],
            "deco2": ["................", ".kkkk...........", ".kBBk...........", ".kBBkk..........",
                      ".kBRBk..........", ".kkkkk.........."],
        }
        cm = {"k": 1, "2": 28, "3": 29, "p": 6, "P": 7, "B": 28, "R": 30}
    for dn, rows in decos.items():
        rows = rows + ["." * 16] * (16 - len(rows))
        reg(f"{theme}_{dn}", from_ascii([r_.ljust(16, ".") for r_ in rows], cm))


# --------------------------------------------------------------------------
# JEFE FINAL: "PAPA" (64x64, 2 frames). Bicho alienigena original.
# --------------------------------------------------------------------------
def boss_sprites():
    """Papa: fantasma-alien gigante con 6 ojos, cerebro expuesto y tentaculos."""
    for f in range(2):
        r = rng(40 + f)
        a = blank(64, 64)
        # silueta de fantasma gigante (cupula + faldon)
        for y in range(64):
            for x in range(64):
                dome = ((x - 31.5) / 27) ** 2 + ((y - 26) / 24) ** 2 <= 1 and y <= 30
                body = 4.5 <= x <= 58.5 and 26 <= y <= 50
                if dome or body:
                    c = 3
                    if x > 46 or y > 44:
                        c = 1 if (x + y) % 9 == 0 else 3
                    if x < 16 and y < 30:
                        c = 4
                    a[y, x] = c
        # faldon rasgado + tentaculos que se mueven
        for t in range(6):
            bx = 8 + t * 10
            ph = (t * 1.7 + f * 1.5)
            for k in range(14):
                x = int(round(bx + 2.5 * math.sin(ph + k / 2.5)))
                y = 50 + k
                wdt = 3 if k < 6 else 2 if k < 11 else 1
                for o in range(-wdt, wdt + 1):
                    if 0 <= x + o < 64 and y < 64:
                        a[y, x + o] = 4 if o < 0 else 3
                if k in (5, 9) and y < 64:
                    a[y, x] = 25  # ventosas
        # cerebro expuesto en la cupula
        for y in range(3, 16):
            for x in range(18, 46):
                if ((x - 32) / 13) ** 2 + ((y - 12) / 9) ** 2 <= 1 and y < 14:
                    a[y, x] = 24 if (x * 3 + y * 5) % 7 > 1 else 16
        for x in range(20, 45, 5):
            a[13, x] = 9  # grapas
            a[14, x] = 27
        # 6 ojos rojos (2 filas)
        glow = 31 if f else 19
        for (ex, ey, rr) in [(17, 20, 3), (32, 18, 4), (47, 20, 3), (22, 27, 2), (42, 27, 2), (32, 26, 2)]:
            for y in range(ey - rr, ey + rr + 1):
                for x in range(ex - rr, ex + rr + 1):
                    if math.hypot(x - ex, y - ey) <= rr:
                        a[y, x] = 1 if math.hypot(x - ex, y - ey) > rr - 0.8 else 30
            a[ey, ex] = glow
        # fauces enormes
        top, bot = (33, 41) if f == 0 else (32, 47)
        for y in range(top, bot + 1):
            for x in range(9, 55):
                if ((x - 32) / 23) ** 2 + ((y - (top + bot) / 2) / ((bot - top) / 2 + 0.5)) ** 2 <= 1:
                    a[y, x] = 1 if y < bot - 2 or f == 0 else 17
        for x in range(11, 54, 3):  # dientes
            for k in range(3):
                if a[top + k, x] == 1 and k <= (2 if x % 2 else 1):
                    a[top + k, x] = 9
            for k in range(3):
                yy = bot - k
                if a[yy, x + 1] in (1, 17) and k <= 1:
                    a[yy, x + 1] = 9
        if f == 1:  # lengua y garganta brillante
            for x in range(26, 39):
                a[bot - 3, x] = 16
                a[bot - 2, x] = 24
        for (x, y0) in [(15, bot), (30, bot), (44, bot)]:  # babas
            ln = int(r.integers(3, 9))
            for k in range(ln):
                if y0 + k < 64:
                    a[y0 + k, x] = 7 if k < ln - 1 else 8
        # cicatrices y puntos de sutura
        for k in range(10):
            a[30 + k // 2, 6 + k] = 17
        for (x, y) in [(8, 29), (10, 30), (12, 31)]:
            a[y, x] = 9
        reg(f"boss{f}", outline(a, 1))


# --------------------------------------------------------------------------
# LOGO (208x40) con letras que gotean
# --------------------------------------------------------------------------
FONT5 = {
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "4": ["#...#", "#...#", "#...#", "#####", "....#", "....#", "....#"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    " ": ["....."] * 7,
}


def logo_sprite():
    text = "PAC4DEAD 67"
    sc = 3
    w = 208
    a = blank(w, 48)
    x0 = 6
    r = rng(5)
    for ch in text:
        g = FONT5[ch]
        for gy, row in enumerate(g):
            for gx, px in enumerate(row):
                if px == "#":
                    col = 12 if ch not in "4" else 16
                    if ch in "67":
                        col = 7
                    for yy in range(sc):
                        for xx in range(sc):
                            yy2 = 4 + gy * sc + yy
                            c = col
                            if yy2 >= 4 + 5 * sc:
                                c = {12: 13, 16: 17, 7: 6}[col]
                            a[yy2, x0 + gx * sc + xx] = c
        x0 += 6 * sc if ch != " " else 4 * sc
    # goteos bajo las letras
    for x in range(w):
        for y in range(46, 0, -1):
            if a[y, x] in (13, 17, 6) and a[y + 1, x] == 0 and r.random() < 0.18:
                ln = int(r.integers(2, 12))
                dc = {13: 7, 17: 16, 6: 7}[int(a[y, x])]
                for k in range(1, ln):
                    if y + k < 47:
                        a[y + k, x] = dc
                if y + ln < 47:
                    a[y + ln, x] = 6
                break
    a = outline(a, 1, diagonal=True)
    reg("logo", a)


# --------------------------------------------------------------------------
# Empaquetado en bancos 256x256 (shelf packing por categorias)
# --------------------------------------------------------------------------
def pack(bank: int, names: list[str]):
    sheet = blank(256, 256)
    x = y = 0
    row_h = 0
    for n in names:
        a = SPRITES[n]
        h, w = a.shape
        if x + w > 256:
            x = 0
            y += row_h
            row_h = 0
        if y + h > 256:
            raise SystemExit(f"bank {bank} lleno en {n}")
        sheet[y:y + h, x:x + w] = a
        ATLAS[n] = {"bank": bank, "u": x, "v": y, "w": w, "h": h}
        x += w
        row_h = max(row_h, h)
    return sheet


def to_rgba(a: np.ndarray) -> Image.Image:
    rgb = RGB[a]
    alpha = np.where(a == 0, 0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([rgb, alpha]), "RGBA")


def to_rgb(a: np.ndarray) -> Image.Image:
    return Image.fromarray(RGB[a], "RGB")


def save_png(a, path: Path, alpha=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    (to_rgba(a) if alpha else to_rgb(a)).save(path)


def category(n: str) -> str:
    for pre, cat in (("player", "player"), ("ghost", "enemies"), ("fruit", "items"), ("weapon", "items"),
                     ("ammo", "items"), ("bullet", "fx"), ("muzzle", "fx"), ("bat_swing", "fx"),
                     ("hit", "fx"), ("hud", "hud"), ("ui", "hud"), ("lvl", "tiles"), ("boss", "boss"),
                     ("logo", "ui")):
        if n.startswith(pre):
            return cat
    return "misc"


def contact_sheet(names, path, scale=4, cols=12, bg=(40, 40, 48)):
    cells = [SPRITES[n] for n in names]
    cw = max(c.shape[1] for c in cells) + 2
    ch = max(c.shape[0] for c in cells) + 2
    rows = (len(cells) + cols - 1) // cols
    img = Image.new("RGB", (cols * cw * scale, rows * ch * scale), bg)
    for i, c in enumerate(cells):
        im = to_rgba(c).resize((c.shape[1] * scale, c.shape[0] * scale), Image.NEAREST)
        img.paste(im, ((i % cols) * cw * scale + scale, (i // cols) * ch * scale + scale), im)
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


def main():
    player_sprites()
    enemy_sprites()
    item_sprites()
    hud_sprites()
    for i, th in enumerate(THEMES):
        tiles_for(th, 100 + i)
    boss_sprites()
    logo_sprite()

    names = list(SPRITES)
    bank0 = [n for n in names if n.startswith(("player", "ghost"))]
    bank1 = [n for n in names if n.startswith(("lvl", "fruit", "weapon", "ammo", "hit", "bat_swing"))] + \
            [n for n in names if SPRITES[n].shape == (8, 8)] + ["ui_frame"]
    bank2 = ["boss0", "boss1", "logo"]
    # 8x8 al final del banco 1 agrupados
    bank1 = [n for n in bank1 if SPRITES[n].shape != (8, 8)] + \
            [n for n in bank1 if SPRITES[n].shape == (8, 8)]
    seen = set()
    bank1 = [n for n in bank1 if not (n in seen or seen.add(n))]
    missing = set(names) - set(bank0) - set(bank1) - set(bank2)
    assert not missing, missing

    for b, lst in enumerate((bank0, bank1, bank2)):
        sheet = pack(b, lst)
        save_png(sheet, OUT / "sheets" / f"bank{b}.png", alpha=False)

    for n, a in SPRITES.items():
        save_png(a, OUT / "png" / category(n) / f"{n}.png")

    (OUT / "atlas.json").write_text(json.dumps({"tile": 16, "colkey": 0, "sprites": ATLAS}, indent=1))
    (OUT / "palette.pyxpal").write_text("\n".join(f"{c:06x}" for c in PALETTE) + "\n")

    prev = OUT / "preview"
    contact_sheet([n for n in names if n.startswith("player") and "blue" not in n and n.endswith(("r0", "r1", "r2", "d0", "u0", "l0")) or n.startswith("player_death")], prev / "player.png", cols=12)
    contact_sheet([n for n in names if n.startswith("player") and "blue" in n and n.endswith(("r0", "r1", "r2", "d0"))], prev / "player_blue.png", cols=12)
    contact_sheet([n for n in names if n.startswith("ghost") and (n.endswith("r0") or n.endswith("r1") or "death" in n)], prev / "enemies.png", cols=10)
    contact_sheet([n for n in names if category(n) in ("items", "fx")], prev / "items.png", cols=8)
    contact_sheet([n for n in names if category(n) == "hud" and n != "ui_frame"], prev / "hud.png", cols=12, scale=6)
    contact_sheet([n for n in names if n.startswith("lvl")], prev / "tiles.png", cols=13)
    contact_sheet(["boss0", "boss1"], prev / "boss.png", cols=2, scale=4)
    contact_sheet(["logo"], prev / "logo.png", cols=1, scale=3)
    print(f"{len(SPRITES)} sprites -> {OUT}")


if __name__ == "__main__":
    main()
