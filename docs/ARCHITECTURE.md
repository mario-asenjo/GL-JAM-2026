# Pac4Dead 67 — Arquitectura

Cada módulo de `game/` ya existe como **esqueleto**: tiene el docstring con su responsabilidad y las firmas
que hay que rellenar (`raise NotImplementedError`). Los números están en `game/config.py` y los nombres
de los sprites, en `game/assets/sprites.py`.

## Carpetas

```
main.py                    entrada: App().run()
assets/                    SOLO datos (png, pyxres, atlas.json, paleta, audio, fuentes). Se genera con tools/
game/
  app.py                   App: pyxel.init, Assets, ajustes, SceneManager, temblor; update/draw por frame
  config.py                todos los números (niveles, velocidades, puntuación, ajustes por defecto)
  core/                    infraestructura sin reglas de juego
    scene.py               Scene + SceneManager (goto / push / pop)
    events.py              Ev + Events (cola de eventos del frame)
    input.py               controles del GDD (único sitio que lee teclas)
    camera.py              Camera (seguir al jugador) + Shake (temblor)
    grid.py                DIRS, dist, bfs, next_step, line_cells (puro)
    timer.py               Timer, Cooldown (en frames)
  assets/                  código de acceso a los datos de /assets
    loader.py              Assets: blt por nombre, texto con fuentes, música y efectos
    sprites.py             nombres de sprites (player(...), ghost(...), tile(...))
  world/                   el mapa
    maze.py                laberinto DFS + bucles, esquinas, candidatos a salida (puro)
    placement.py           reparto de arma, munición y frutas (puro)
    level.py               Level: rejilla, objetos, salidas, puertas
    tiles.py               dibujar el nivel visible
  components/              entidades con estado + dibujo
    player.py  ghost.py  boss.py  effects.py
  systems/                 reglas sobre varias entidades
    ai.py                  Enemies: aparición, patrulla, persecución, contacto
    combat.py              Combat: hitscan AK/Glock, bate con empuje
    vision.py              Vision: radio 10 + niebla
    scoring.py             ScoreKeeper + fórmula (puro)
    audio.py               eventos → efectos
    progression.py         Phase: fases de la partida
  ui/                      hud.py  minimap.py  widgets.py (Menu, Slider, Toggle, Choice, TextInput, marco)
  scenes/                  title.py  play.py  pause.py  settings.py  highscores.py  gameover.py
  data/storage.py          ajustes + highscores en JSON
tests/                     aceptación: pasan cuando el juego está completo
tools/                     generadores de assets, maquetas y galería (no forman parte del juego)
```

**Regla de dependencias:** `scenes → systems/components/world/ui → core/assets/config`. Nunca al revés.
`core/grid.py`, `core/events.py`, `core/timer.py`, `world/maze.py`, `world/placement.py` y `systems/scoring.py` no importan pyxel, así se pueden testear solos.

## Escenas

```mermaid
stateDiagram-v2
    [*] --> Title
    Title --> Play: Jugar
    Title --> Highscores
    Title --> Settings: push
    Settings --> Title: pop
    Play --> Pause: ESC (push)
    Pause --> Play: Continuar / ESC (pop)
    Pause --> Settings: push
    Pause --> Title: Salir (sin guardar)
    Play --> Play: salida → siguiente nivel
    Play --> GameOver: muerte (vidas o papá)
    GameOver --> Highscores: Enter (guarda)
    GameOver --> Title: ESC
    Highscores --> Title
```

## Fases dentro de PlayScene (`systems/progression.py`)

```mermaid
stateDiagram-v2
    [*] --> INTRO: jingle level_start
    INTRO --> PLAYING
    PLAYING --> CLEARED: 0 fantasmas → abrir 2 salidas
    PLAYING --> DEAD: vidas = 0
    CLEARED --> [*]: pisar salida (niveles 1-2) → PlayScene(n+1)
    CLEARED --> TEXT: nivel 3 y ≤ 4 celdas de una salida → puertas cerradas
    TEXT --> BOSS_WAIT: texto completo
    BOSS_WAIT --> BOSS: 2 s → papá + temblor + música boss
    BOSS --> DEAD: papá te toca
    DEAD --> [*]: GameOverScene
```

## Un frame de juego

1. `App.update` → `SceneManager.update` → escena de arriba.
2. `PlayScene.update`: entrada → jugador → combate → enemigos → papá → efectos → nivel → reglas de fase.
3. Los sistemas **emiten eventos** (`Events.emit`). Al final del frame `ScoreKeeper.on_events`,
   `audio.play_event_sounds` y los temblores los consumen, y se vacía la cola.
4. `PlayScene.draw`: cámara (+ temblor) → tiles → objetos → fantasmas → jugador → papá → efectos →
   niebla → minimapa → `pyxel.camera()` → HUD → textos.

## Contratos que comprueban los tests

| Test | Módulo | Qué exige |
|---|---|---|
| `test_config_assets.py` | config, sprites, audio | números del addendum, que existan todos los sprites y audios (**ya pasa**) |
| `test_maze.py` | world/maze.py | lados impares, borde, todo conectado, bucles, determinista, < 50 ms |
| `test_grid.py` | core/grid.py | bfs, next_step, line_cells, dist |
| `test_scoring.py` | systems/scoring.py | fórmula exacta y eventos |
| `test_storage.py` | data/storage.py | ida y vuelta, ficheros corruptos, top 10 |
| `test_smoke.py` | todo | partida completa sin ventana con `App(headless=True)` y teclas simuladas |

`uv run pytest -q` (y el workflow **test** de GitHub en cada push).
