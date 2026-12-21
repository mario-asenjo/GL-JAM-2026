"""Efectos visuales de vida corta: bala (bullet_h/v viajando por las celdas del hitscan),
muzzle_flash, bat_swing0..2, hit_spark, ghost_death0..3, texto flotante (+10).

    fx = Effects(); fx.spawn("hit_spark", x, y, frames=6); fx.update(); fx.draw(assets, camera)

Tipos: "bullet" (to=(x, y), vertical=bool), "muzzle_flash", "hit_spark", "bat_swing" (rotate=grados),
"text" (text=str, col=int), "particle" (vx, vy, col). Coordenadas de mundo en px (esquina sup-izq).
"""
from __future__ import annotations

import random

import pyxel

DEFAULT_FRAMES = {"bullet": 4, "muzzle_flash": 3, "hit_spark": 6, "bat_swing": 6, "text": 26, "particle": 14}


class Effects:
    def __init__(self):
        self.items: list[dict] = []

    def spawn(self, kind: str, x: float, y: float, **kw) -> None:
        frames = kw.pop("frames", DEFAULT_FRAMES.get(kind, 8))
        self.items.append({"kind": kind, "x": x, "y": y, "t": 0, "frames": frames, **kw})

    def burst(self, x: float, y: float, cols, n: int = 8, speed: float = 2.0) -> None:
        """Pequena explosion de particulas (muertes, recogidas)."""
        for _ in range(n):
            self.spawn("particle", x, y, vx=random.uniform(-speed, speed), vy=random.uniform(-speed, speed * 0.5),
                       col=random.choice(cols), frames=random.randint(8, 16))

    def update(self) -> None:
        for e in self.items:
            e["t"] += 1
            if e["kind"] == "particle":
                e["x"] += e["vx"]
                e["y"] += e["vy"]
                e["vy"] += 0.15
                e["vx"] *= 0.9
        self.items = [e for e in self.items if e["t"] < e["frames"]]

    def draw(self, assets, camera) -> None:
        for e in self.items:
            k, x, y, p = e["kind"], e["x"], e["y"], e["t"] / e["frames"]
            if k == "bullet":
                tx, ty = e["to"]
                assets.blt(round(x + (tx - x) * p), round(y + (ty - y) * p), "bullet_v" if e["vertical"] else "bullet_h")
            elif k == "bat_swing":
                assets.blt(round(x), round(y), f"bat_swing{min(2, e['t'] * 3 // e['frames'])}", rotate=e.get("rotate", 0))
            elif k == "text":
                s = e["text"]
                ty = round(y - 14 * min(1.0, p * 2))
                if p < 0.8 or e["t"] % 2:
                    assets.text(round(x) - assets.text_width(s) // 2, ty, s, e.get("col", 12), border=1)
            elif k == "particle":
                pyxel.pset(round(x), round(y), e["col"])
            else:  # muzzle_flash, hit_spark: sprites tal cual
                assets.blt(round(x), round(y), k)
