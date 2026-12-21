# Pac4Dead 67 — Plan de implementación (una iteración, de principio a fin)

**Una sola iteración** de una persona con su agente. El agente sigue los pasos en orden, sin parar entre ellos.
Al terminar cada paso, el juego arranca, los tests de ese paso pasan y se hace commit con su tag.
La persona prueba los pasos jugables (marcados con 🎮) mientras el agente sigue con el siguiente.

Documentos:
- `AGENTS.md`: reglas.
- `docs/GDD_ADDENDUM.md`: diseño cerrado.
- `docs/ARCHITECTURE.md`: carpetas, escenas, fases y contratos.
- `ASSETS.md`: nombres de assets.
- `game/config.py`: todos los números.

Cada módulo de `game/` ya tiene su docstring y sus firmas: **implementar = rellenar los `NotImplementedError`**,
sin cambiar las firmas que usan los tests.

## Pasos

| # | Paso | Módulos | Listo cuando | Tag | Tiempo |
|---|---|---|---|---|---|
| 1 | Base pura | `core/grid.py`, `core/timer.py`, `world/maze.py`, `world/placement.py`, `systems/scoring.py`, `data/storage.py` | `pytest tests/test_grid.py tests/test_maze.py tests/test_scoring.py tests/test_storage.py` en verde | `s1` | 0:30 |
| 2 | Motor y menú | `app.py`, `core/scene.py`, `core/input.py`, `core/camera.py`, `ui/widgets.py` (Menu + draw_frame), `scenes/title.py` (Jugar / Salir) | `uv run main.py` muestra el logo y el menú con música | `s2` | 0:25 |
| 3 🎮 | Explorar | `world/level.py`, `world/tiles.py`, `components/player.py` (movimiento y dibujo), `systems/vision.py`, `scenes/play.py` (INTRO → PLAYING) | Te mueves por el laberinto del nivel 1 a oscuras, con la cámara centrada | `s3` | 0:40 |
| 4 🎮 | Pelear | `systems/ai.py`, `components/ghost.py`, `systems/combat.py`, `components/effects.py`, `systems/audio.py`, vidas e invencibilidad en `player.py` | **Nivel 1 jugable**: coger la AK y matar a 4 fantasmas, o morir | `s4` | 0:50 |
| 5 🎮 | Tres niveles | Objetos, munición y frutas (Q/E, escudo), `ui/minimap.py`, salidas, `PlayScene(n+1)` con *carry*, Glock y bate con empuje, `debug_*` | Partida de los 3 niveles seguidos | `s5` | 0:45 |
| 6 🎮 | Final y puntuación | `components/boss.py`, fases TEXT / BOSS_WAIT / BOSS / DEAD, `ScoreKeeper` conectado, `widgets.TextInput`, `scenes/gameover.py`, `scenes/highscores.py` | **`tests/test_smoke.py` en verde**: juego completo | `s6` | 0:40 |
| 7 🎮 | Pantallas restantes | `ui/hud.py` completo, `scenes/pause.py`, `scenes/settings.py` (+ `apply_settings`), menú completo (Highscores / Ajustes) | Todas las pantallas del GDD; **`uv run pytest` entero en verde** | `s7` | 0:35 |
| 8 🎮 | Pulido | Temblores, destellos, `+10` flotante, jingles, equilibrado en `config.py` (velocidades, cadencias) | Una partida completa se siente bien | `s8` | 0:25 |
| 9 | Entrega | Workflow **build** en GitHub (web + Windows/macOS/Linux); probar el HTML servido en local y un ejecutable en una carpeta limpia; capturas; créditos de `ASSETS.md` en la página | Se puede descargar y jugar sin Python | `v1.0` | 0:30 |

**Estimación realista: 5 h** (4 h 40 min de pasos más las pruebas en paralelo). Optimista: 4 h. Pesimista: 6,5 h.
Lo más arriesgado es el paso 4 (IA) y el paso 6 (final).

### Puntos de control

- **2:30 h:** el paso 4 debe estar hecho. Si no, aplica los recortes 1-3.
- **3:30 h:** el paso 6 debe estar hecho, porque con eso el juego ya está completo. A partir de aquí solo entra lo que quepa antes del paso 9.
- **El paso 9 no se recorta nunca.** Si el reloj aprieta, se salta directamente del paso que toque al 9.

El orden pone el juego completo (paso 6) antes que los menús y el HUD completos (paso 7) a propósito: un juego
entero con pantallas mínimas vale más que unas pantallas perfectas con el juego a medias.

## Definición de "hecho"

- [ ] `uv run pytest -q` en verde (y el workflow **test** en verde en GitHub)
- [ ] `uv run main.py` → menú → 3 niveles → papá → Game Over → nombre → highscores, sin errores
- [ ] Controles del GDD: WASD, Enter o clic, E, Q, ESC
- [ ] HUD como en `assets/preview/mockup_*.png`
- [ ] Ajustes que se aplican y se guardan; highscores que se conservan al reiniciar
- [ ] Build web y ejecutables generados por el workflow **build**, probados en una carpeta limpia

## Lista de recortes (en este orden)

1. Filtro de pantalla y brillo en ajustes (se quedan volumen y pantalla completa).
2. Escala de ventana en ajustes.
3. Minimapa de la Platalinterna → radio de visión `VISION_RADIUS_FLASH` durante 2 s.
4. Animación de apertura de salidas → aparecen abiertas.
5. Bonus de precisión en la puntuación (ajustar `test_scoring.py` a la vez).
6. Pulido del paso 8 más allá de la música y los efectos.

Esto no se recorta nunca: los 3 niveles, papá, Game Over con highscore, y la web o el ejecutable.

## Si algo se rompe

- Volver al último tag (`git reset --hard s4`) y aplicar el siguiente recorte antes que perder más de 20 min.
- Los atajos `DEBUG = True` en `config.py` (F1 limpiar nivel, F2 ir a la salida, F3 +vida) sirven para probar el final sin jugar entero.
