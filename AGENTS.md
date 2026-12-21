# Pac4Dead 67 — instrucciones para agentes (Claude Code, Codex, Cursor…)

For any game-development task, load the `router` skill first and follow the skill it points to.
(Skills: `npx skills add gamedev-skills/awesome-gamedev-agent-skills -y`. No hay skill de pyxel:
usa `game-jam`, `procedural-gen`, `game-ai`, `game-feel`, `game-ui-ux`, `audio-design`, `create-game-assets`.)

## Proyecto
- Juego de la GlitchLabs Game Jam 2026 en **pyxel 3.0.x** con Python ≥ 3.11, gestionado con **uv**.
- GDD original: lo tiene el equipo. Decisiones que faltaban: `docs/GDD_ADDENDUM.md` (manda sobre suposiciones).
- Plan, reparto A/B y contrato entre módulos: `docs/PLAN.md`. Toca solo los ficheros de tu columna.
- Assets: `ASSETS.md` (catálogo de nombres). Cárgalos SIEMPRE con `assets/loader.py::Assets`.

## Reglas
- Resolución 512x384, 30 fps, celdas de 16 px, `quit_key=pyxel.KEY_NONE` (ESC = pausa).
- Paleta de 32 colores (`assets/palette.pyxpal`); el color 0 es transparente. No uses `pyxel.colors` por defecto.
- No edites `assets/pac4dead.pyxres`, `assets/sheets/*` ni `assets/atlas.json` a mano: se regeneran con
  `uv run tools/build_assets.py && uv run tools/build_pyxres.py`. Para cambiar un sprite, edita `tools/build_assets.py`.
- Audio: música por canal 0 (`Assets.play_music`), efectos por canales 1-3 (`Assets.sfx`).
- Nada de sprites, música o sonidos con copyright de juegos comerciales.
- Rutas de ficheros siempre relativas a `Path(__file__)` (el ejecutable de PyInstaller y la web lo necesitan).
- Commits pequeños y a menudo, en ramas propias; integrar en `main` con PR para no pisarse entre los dos.

## Comandos
```bash
uv sync                    # entorno
uv run main.py             # jugar
uv run tools/gallery.py    # ver/escuchar assets
```
