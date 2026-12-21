# Pac4Dead 67

Pac-Man zombificado para la **GlitchLabs Game Jam 2026**, hecho con [pyxel](https://github.com/kitao/pyxel).
Visión reducida, laberintos aleatorios, tres niveles con armas cada vez más cortas… y papá esperando al final.

![maqueta](assets/preview/mockup_boss.png)

## Arrancar

```bash
# 1. instala uv: https://docs.astral.sh/uv/getting-started/installation/
uv sync
uv run tools/gallery.py    # visor de assets (A/D páginas, W/S + ENTER audio)
uv run main.py             # el juego
uv run pytest -q           # tests de aceptación
```

Controles: **WASD** moverse · **Enter / clic izquierdo** disparar o batear · **Q** cambiar fruta · **E** usar fruta · **ESC** pausa.

## Documentación

- [`ASSETS.md`](ASSETS.md): catálogo de sprites, música y efectos, y cómo usarlos.
- [`docs/GDD_ADDENDUM.md`](docs/GDD_ADDENDUM.md): decisiones que faltaban en el GDD (combate, IA, puntuación, escenas, empaquetado).
- [`docs/PLAN.md`](docs/PLAN.md): plan de implementación, definición de hecho, recortes y estimación.
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md): carpetas, escenas, fases y contratos.
- [`AGENTS.md`](AGENTS.md): reglas para los agentes de IA del equipo.

## Empaquetado

- Web: `uv run pyxel package . main.py && uv run pyxel app2html pac4dead67.pyxapp`
- Ejecutables Windows / macOS / Linux: workflow **build** en GitHub Actions (manual o con release).
