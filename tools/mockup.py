# /// script
# requires-python = ">=3.11"
# dependencies = ["pyxel>=3.0", "pillow>=10"]
# ///
"""Renderiza maquetas (sin jugabilidad) de la pantalla de juego para validar assets y layout.

    uv run tools/mockup.py   ->  assets/preview/mockup_*.png
Resolucion logica propuesta: 512x384, celdas de 16 px, vision radio 10 (21x21 celdas = 336 px).
"""
import json
import random
import sys
from pathlib import Path

import pyxel
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from assets.loader import Assets  # noqa: E402

W, H, T, VIS = 512, 384, 16, 10
PAL = [int(l, 16) for l in (ROOT / "assets/palette.pyxpal").read_text().split()]


def maze(n, seed):
    """Laberinto 'perfecto' por DFS iterativo + quitar muros extra (estilo pac: con bucles)."""
    r = random.Random(seed)
    g = [[1] * n for _ in range(n)]
    st = [(1, 1)]
    g[1][1] = 0
    while st:
        x, y = st[-1]
        nb = [(x + dx, y + dy, dx, dy) for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2))
              if 0 < x + dx < n - 1 and 0 < y + dy < n - 1 and g[y + dy][x + dx]]
        if not nb:
            st.pop()
            continue
        nx, ny, dx, dy = r.choice(nb)
        g[y + dy // 2][x + dx // 2] = 0
        g[ny][nx] = 0
        st.append((nx, ny))
    for _ in range(n * n // 10):
        x, y = r.randrange(1, n - 1), r.randrange(1, n - 1)
        if g[y][x] and ((g[y][x - 1] == 0 and g[y][x + 1] == 0) or (g[y - 1][x] == 0 and g[y + 1][x] == 0)):
            g[y][x] = 0
    return g


def scene(A, lvl, n, seed, boss=False, shield=False, weapon="ak"):
    g = maze(n, seed)
    r = random.Random(seed)
    px, py = n // 2 | 1, n // 2 | 1
    g[py][px] = 0
    ox, oy = W // 2 - T // 2 - px * T, H // 2 - T // 2 - py * T
    pyxel.cls(1 if not boss else 3)
    th = f"lvl{lvl}"
    for y in range(n):
        for x in range(n):
            d2 = (x - px) ** 2 + (y - py) ** 2
            if d2 > VIS * VIS:
                continue
            sx, sy = ox + x * T, oy + y * T
            if g[y][x]:
                below = y + 1 < n and g[y + 1][x] == 0
                A.blt(sx, sy, f"{th}_wall_front" if below else f"{th}_wall", colkey=None)
            else:
                A.blt(sx, sy, f"{th}_floor{(x * 7 + y * 13) % 3}", colkey=None)
                if (x * 31 + y * 17) % 23 == 0:
                    A.blt(sx, sy, f"{th}_deco{(x + y) % 3}")
    # salidas abiertas
    exits = [(x, y) for y in range(1, n - 1) for x in (0, n - 1) if g[y][1 if x == 0 else n - 2] == 0][:2]
    # objetos y enemigos cerca del jugador
    free = [(x, y) for y in range(n) for x in range(n) if not g[y][x] and 2 < abs(x - px) + abs(y - py) < 9]
    r.shuffle(free)
    items = ["fruit_platalinterna", "fruit_framvida", "fruit_nuezcoraza", f"weapon_{weapon}", "ammo_pack"]
    for it, (x, y) in zip(items, free):
        A.blt(ox + x * T, oy + y * T, it)
    ghosts = ["red", "pink", "cyan", "orange", "lime", "purple", "blue", "bone"][: (3 if not boss else 0) + lvl]
    for k, (gname, (x, y)) in enumerate(zip(ghosts, free[5:])):
        A.blt(ox + x * T, oy + y * T, f"ghost_{gname}_{'rlud'[k % 4]}{k % 2}")
    # jugador + disparo
    skin = "_blue" if shield else ""
    A.blt(ox + px * T, oy + py * T, f"player_{weapon}{skin}_r0")
    if weapon == "bat":
        A.blt(ox + px * T + 14, oy + py * T, "bat_swing1")
    else:
        A.blt(ox + px * T + 16, oy + py * T + 4, "muzzle_flash")
        A.blt(ox + px * T + 40, oy + py * T + 4, "bullet_h")
    # niebla: borde con tramado
    for y in range(-1, 2 * VIS + 2):
        for x in range(-1, 2 * VIS + 2):
            cx, cy = px - VIS + x, py - VIS + y
            d2 = (cx - px) ** 2 + (cy - py) ** 2
            if (VIS - 1.5) ** 2 < d2 <= VIS * VIS:
                pyxel.dither(0.5)
                pyxel.rect(ox + cx * T, oy + cy * T, T, T, 1)
                pyxel.dither(1.0)
    if boss:
        A.blt(W // 2 - 32, 70, "boss1", scale=2.0)
        msg = "¿Pensabas que podías escapar de papá...?"
        A.text((W - A.text_width(msg, True)) // 2, 20, msg, 30, big=True, border=1)
    # HUD: arriba-derecha nivel, fantasmas, cancion
    pyxel.rect(W - 98, 4, 94, 44, 1)
    pyxel.rectb(W - 98, 4, 94, 44, 6)
    A.text(W - 92, 8, f"NIVEL {lvl}/3", 9)
    A.blt(W - 92, 22, "hud_skull")
    A.text(W - 80, 21, f"x {len(ghosts)}", 9)
    A.blt(W - 92, 35, "hud_note")
    title = A.music_meta[["level1", "level2", "level3"][lvl - 1] if not boss else "boss"]["title"]
    A.text(W - 80, 34, title[:13], 7)
    # HUD: abajo-izquierda frutas, vidas+escudo, arma+municion
    by = H - 70
    for k, f in enumerate(["fruit_platalinterna", "fruit_framvida"] + (["fruit_nuezcoraza"] if lvl == 2 else [])):
        A.blt(6 + k * 18, by, f)
    A.text(6, by + 17, "[E]", 10)
    for k in range(3):
        A.blt(6 + k * 10, by + 30, "hud_heart" if k < 2 else "hud_heart_empty")
    if shield:
        A.blt(38, by + 30, "hud_shield")
    A.blt(6, by + 44, f"weapon_{weapon}")
    if weapon != "bat":
        A.blt(26, by + 48, "hud_bullet")
        A.text(36, by + 48, "x 8", 9)
    A.text(6, 6, "SCORE 00120", 9)


def grab(path):
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        for x in range(W):
            c = PAL[pyxel.screen.pget(x, y)]
            px[x, y] = (c >> 16, (c >> 8) & 255, c & 255)
    img.resize((W * 2, H * 2), Image.NEAREST).save(path)


def main():
    pyxel.init(W, H, headless=True)
    A = Assets()
    # chequeo: los colores del pyxres coinciden con el atlas
    b, u, v, w, h = A.spr("player_r0")
    assert pyxel.images[b].pget(u + 7, v + 7) == 12, "paleta desalineada"
    out = ROOT / "assets/preview"
    scene(A, 1, 25, 1, weapon="ak")
    grab(out / "mockup_lvl1.png")
    scene(A, 2, 31, 2, weapon="glock", shield=True)
    grab(out / "mockup_lvl2.png")
    scene(A, 3, 35, 3, weapon="bat")
    grab(out / "mockup_lvl3.png")
    scene(A, 3, 35, 4, weapon="bat", boss=True)
    grab(out / "mockup_boss.png")
    print("ok")


if __name__ == "__main__":
    main()
