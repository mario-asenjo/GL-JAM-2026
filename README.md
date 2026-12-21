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

Controles: **WASD** moverse · **Enter / clic izquierdo** disparar o batear (mantener = automático y
retroceder sin girarte) · **Q** cambiar fruta · **E** usar fruta · **ESC** pausa.

## Cómo se juega

1. Empiezas con 1 vida de 3 en el centro de un laberinto a oscuras (ves 10 celdas).
2. Busca el arma del nivel (AK → Glock → bate) y la munición, y acaba con todos los fantasmas.
   Se levantan de sus tumbas a los 4 s; si te ven (un **!** encima), te persiguen.
3. Frutas: **Framvida** +1 vida · **Platalinterna** mapa entero 2 s · **Nuezcoraza** (nivel 2) escudo de 1 golpe.
4. Con el nivel limpio se abren 2 salidas en el borde. En el nivel 3… papá te espera.
5. Puntos: 10 por fantasma, bonus de precisión y de tiempo, +100 por llegar a papá, −5 por golpe.

Para probar rápido: `DEBUG = True` en `game/config.py` (F1 limpia el nivel, F2 te lleva a la salida, F3 +1 vida).

## Créditos

- Juego, sprites y efectos: equipo Pac4Dead 67 (GlitchLabs Game Jam 2026), generados con `tools/`.
- Música por defecto: **Juhani Junkala** (OpenGameArt), CC0. La banda sonora original del equipo se elige en Ajustes → Música.
- Fuentes: PixelMplus (itouhiro), licencia M+ FONTS. Detalle en [`ASSETS.md`](ASSETS.md#licencias-y-procedencia).

## Documentación

- [`ASSETS.md`](ASSETS.md): catálogo de sprites, música y efectos, y cómo usarlos.
- [`docs/GDD_ADDENDUM.md`](docs/GDD_ADDENDUM.md): decisiones que faltaban en el GDD (combate, IA, puntuación, escenas, empaquetado).
- [`docs/PLAN.md`](docs/PLAN.md): plan de implementación, definición de hecho, recortes y estimación.
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md): carpetas, escenas, fases y contratos.
- [`AGENTS.md`](AGENTS.md): reglas para los agentes de IA del equipo.

## Empaquetado

- Web: `uv run pyxel package . main.py && uv run pyxel app2html pac4dead67.pyxapp`
- Ejecutables Windows / macOS / Linux: workflow **build** en GitHub Actions (manual o con release).
