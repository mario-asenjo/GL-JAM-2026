# Pac4Dead 67 — Plan de implementación (2 personas + 2 agentes)

Objetivo: tener una entrega jugable en **~6 h de reloj**, de las que la última hora es colchón para
empaquetar y probar. Cada persona trabaja con su agente en **ficheros distintos**. Así los merges no
chocan. Las reglas están en `AGENTS.md` y las decisiones de diseño en `docs/GDD_ADDENDUM.md`.

## Reparto

| | **A: Mario, "el mundo y el jugador"** | **B: compañero, "los enemigos y todo lo que rodea al juego"** |
|---|---|---|
| Ficheros | `game/level.py`, `game/player.py`, `game/combat.py`, `game/items.py`, `game/fog.py`, `game/scenes/play.py` | `game/enemies.py`, `game/boss.py`, `game/score.py`, `game/hud.py`, `game/scenes/{menu,pause,settings,highscores,gameover}.py`, `game/storage.py` |
| Contenido | Laberinto DFS, salidas, movimiento por celdas, cámara, niebla, disparo hitscan y bate, armas, munición, frutas (Q/E), escudo, vidas, invencibilidad, paso de nivel, Platalinterna (minimapa) | IA (patrulla, persecución con BFS), aparición en esquinas, muerte de fantasmas, secuencia de papá (texto, temblor, persecución), puntuación, HUD, menús, ajustes, highscores, Game Over con nombre |

Los ficheros comunes (`main.py`, `game/config.py`, `game/core.py`) los crea **A en el hito 0** y después
casi no se tocan. Si hay que cambiarlos, se hace en un PR pequeño y aparte.

## Contrato entre los dos (hito 0, lo escribe A en 30 min)

```python
# game/core.py
class Scene:                      # todas las pantallas
    def update(self, app): ...    # app.goto(SceneX(...)) para cambiar de escena
    def draw(self, app): ...

class Events(list):               # cola de eventos del frame; play.py la vacía al final
    # ("enemy_killed", ghost) ("shot", hit: bool) ("player_hit", blocked: bool)
    # ("pickup", kind) ("level_cleared",) ("near_exit_final",) ("player_dead",)
    ...

# game/level.py (A) — lo que necesita B
class Level:
    n: int; size: int; grid: list[list[int]]   # 1 = muro
    def is_wall(self, x, y) -> bool: ...
    def neighbors(self, x, y) -> list[tuple[int, int]]: ...
    corners: list[tuple[int, int]]             # celdas de aparición
    exits: list[tuple[int, int]]               # vacía hasta limpiar el nivel

# game/enemies.py (B) — lo que usa A
class Ghost:
    x: int; y: int; hp: int; color: str
    def damage(self, n: int, knockback: tuple[int, int] | None = None): ...
class Enemies:
    def __init__(self, level, count, hp): ...
    def update(self, level, player, events): ...
    def draw(self, A, cam_x, cam_y, visible): ...
    def at(self, x, y) -> Ghost | None: ...
    alive: list[Ghost]
```

`game/config.py` tiene los números de cada nivel (tamaño, enemigos, vida, arma, alcance, munición y
velocidades), sacados del addendum. Ajustar dificultad = tocar solo este fichero.

## Hitos

| Hora | A (Mario) | B (compañero) | Al acabar |
|---|---|---|---|
| **0:00–0:30** · H0 | `main.py`, `core.py`, `config.py`, stub de `Level` con un mapa fijo, PR a `main` | Lee los docs, abre `tools/gallery.py`, empieza `menu.py` (ya puede usar `Assets`) | Los dos parten del mismo `main` |
| **0:30–2:00** · H1 | Laberinto real, jugador por celdas, cámara, niebla, disparo AK hitscan | `Enemies`: patrulla, persecución BFS, contacto, muerte; `hud.py` con datos falsos | — |
| **2:00–2:30** · Integración 1 | Merge de los dos PRs y prueba juntos | ídem | **Nivel 1 jugable**: matar a 4 fantasmas y ver las salidas |
| **2:30–4:00** · H2 | Objetos y munición, frutas Q/E + escudo, vidas e invencibilidad, salidas → niveles 2 y 3, Glock, bate con empuje, minimapa | `score.py` + eventos, `boss.py` (puertas, texto, temblor, papá), `gameover` con nombre + `highscores` + `storage`, `pause`, `settings` | — |
| **4:00–4:30** · Integración 2 | Merge, partida completa de principio a fin | ídem | **Juego completo**: menú → 3 niveles → papá → Game Over → highscore |
| **4:30–5:15** · Pulido | Sensación de juego: parpadeo al recibir daño, temblor al disparar, chispas, equilibrar `config.py` | Música por escena, efectos en todos los eventos, ajustes aplicados de verdad | Congelación de funciones |
| **5:15–6:00** · Entrega | Workflow **build** (web + ejecutables) y prueba en carpeta limpia | Capturas, texto de la entrega y créditos (`ASSETS.md`) | **Entregado** |

Rama por persona (`a/...`, `b/...`) y un PR por hito. Así cada uno integra cuando le toca y nunca se trabaja directamente en `main`.

## Estimación

- **Realista: 6 h** con los agentes (unas 4,5 h de construir, 0,75 h de pulir y 0,75 h de entregar).
- **Optimista: 4,5 h**, si las integraciones salen a la primera.
- **Pesimista: 8 h**: suele pasar si se atasca la IA de los fantasmas o la escena final. Para no llegar ahí, mira la lista de recortes.

Lo que más tiempo ahorra es que el contrato del hito 0 quede cerrado antes de separarse.
Lo que más riesgo tiene es la **integración 1**: hay que llegar a ella antes de 2:30 aunque falten cosas.

## Lista de recortes (en este orden, si a las 4:00 no está el juego completo)

1. Filtro de pantalla y brillo en ajustes (se quedan volumen y pantalla completa).
2. Minimapa de la Platalinterna → se sustituye por subir el radio de visión a 30 durante 2 s.
3. Animación de apertura de salidas (`exit_open0..2`) → la salida aparece abierta directamente.
4. Escala de ventana en ajustes.
5. Bonus de precisión en la puntuación.

Esto no se recorta nunca: los 3 niveles, papá, Game Over con highscore y el ejecutable o la web.

## Cómo pedírselo a cada agente

> Lee `AGENTS.md`, `docs/GDD_ADDENDUM.md` y `docs/PLAN.md`. Soy la persona **A** (o **B**). Implementa
> el hito **H1** de mi columna, solo en mis ficheros y respetando el contrato de `game/core.py`.
> Haz commits pequeños en la rama `a/h1` y abre un PR a `main` cuando el hito funcione con `uv run main.py`.
