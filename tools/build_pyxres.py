# /// script
# requires-python = ">=3.11"
# dependencies = ["pyxel>=3.0"]
# ///
"""Empaqueta assets/sheets/bank{0,1,2}.png en assets/pac4dead.pyxres (con la paleta)."""
from pathlib import Path

import pyxel

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "assets"

pyxel.init(256, 256, headless=True)
pyxel.load_pal(str(A / "palette.pyxpal"))
for b in range(3):
    pyxel.images[b].load(0, 0, str(A / "sheets" / f"bank{b}.png"))
pyxel.save(str(A / "pac4dead.pyxres"))
print("ok ->", A / "pac4dead.pyxres", "colores:", len(list(pyxel.colors)))
