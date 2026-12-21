# Pac4Dead 67 — Plan de implementación (1 persona + su agente)

Objetivo: entrega jugable en **~5 h de reloj**. El agente escribe el código. Mario prueba cada hito
(5-10 min), decide y encarga el siguiente. Todo es secuencial y **cada hito termina con algo que se
puede jugar**: si el tiempo se acaba, se entrega el último hito que funcione.

Fuentes de verdad: `AGENTS.md` (reglas), `docs/GDD_ADDENDUM.md` (diseño cerrado), `ASSETS.md` (nombres de assets).

## Cómo trabajar rápido

- **Una sesión del agente por hito**, con el prompt de abajo. Al acabar: `uv run main.py`, 5 min de prueba, commit.
- **Directo a `main`** con commits pequeños, sin ramas ni PRs (no hay nadie con quien chocar). Una etiqueta por hito
  (`git tag h3`) para volver atrás si algo se rompe.
- **Todos los números en `game/config.py`.** Equilibrar = editar ese fichero, sin tocar la lógica.
- Mientras el agente trabaja, Mario prueba el hito anterior o prepara la página de entrega. No hay que esperar mirando.
- Si un hito pasa de 1,5 veces su tiempo, se aplica el primer recorte de la lista y se sigue.

## Estructura de ficheros

```
main.py                 arranque: pyxel.init(512, 384, fps=30, quit_key=KEY_NONE), Assets, App con escena actual
game/config.py          números por nivel (tamaño, enemigos, vida, arma, alcance, munición, velocidades)
game/core.py            App (goto(escena), assets, ajustes, temblor de pantalla), clase base Scene
game/level.py           laberinto DFS + bucles, esquinas, colocación de objetos, salidas
game/player.py          movimiento por celdas, vidas, escudo, invencibilidad, inventario
game/combat.py          hitscan AK/Glock, bate con empuje, efectos
game/enemies.py         patrulla, persecución BFS, contacto, muerte
game/boss.py            puertas, texto, aparición de papá, persecución, muerte segura
game/score.py           fórmula de puntuación del addendum
game/hud.py             HUD (abajo-izquierda, arriba-derecha, arriba-izquierda)
game/storage.py         ajustes + highscores en JSON (pyxel.user_data_dir)
game/scenes/            play.py, menu.py, pause.py, settings.py, highscores.py, gameover.py
```

## Hitos (en orden)

| # | Hito | Qué incluye | Se puede probar | Tiempo |
|---|---|---|---|---|
| **H0** | Esqueleto | `main.py`, `core.py` (App, Scene, cambio de escena), `config.py`, menú mínimo (Jugar / Salir), escena de juego vacía, ESC vuelve al menú | `uv run main.py` abre el menú y entra en el juego | 0:20 |
| **H1** | Laberinto y jugador | `level.py` (DFS 25/31/35 + ~10 % de bucles), tiles del nivel con `wall_front`, jugador por celdas con interpolación y WASD, cámara centrada, niebla de radio 10 con borde tramado | Te mueves por un laberinto a oscuras | 0:40 |
| **H2** | Enemigos y combate | `enemies.py` (4 esquinas, patrulla, persecución BFS ≤ 12 / > 16, `enemy_alert`), contacto = −1 vida + 1 s de invencibilidad con parpadeo, Game Over provisional (vuelta al menú), AK hitscan de 4 celdas con munición, `hit_spark` y `ghost_death` | **Nivel 1 jugable**: encontrar el arma y matar a 4 fantasmas | 0:50 |
| **H3** | Bucle de 3 niveles | Objetos y munición en packs de 4 (regla del addendum), frutas con Q/E (Platalinterna con minimapa 2 s, Framvida, Nuezcoraza + escudo azul), salidas al limpiar el nivel (`exit_open0..2`), niveles 2 (Glock, 2 celdas, 6 enemigos con 4 de vida) y 3 (bate con empuje de 3, 8 enemigos), vidas que se conservan | Partida de los 3 niveles seguidos | 0:50 |
| **H4** | Papá y final | `boss.py`: a ≤ 4 celdas de una salida del nivel 3 se cierran las puertas (`gate`), se escribe el texto letra a letra, a los 2 s aparece papá (`boss0/1` a escala 2) con temblor y música `boss`, atraviesa muros, los golpes no le hacen daño, te toca y mueres. `score.py` con la fórmula completa (+100 por llegar). Game Over con nombre y guardado del top 10 en `storage.py` | **Juego completo** de principio a fin | 0:40 |
| **H5** | Menús y HUD | HUD completo del addendum (frutas + seleccionada, vidas, escudo, arma, balas, nivel, fantasmas restantes, título de la canción, puntos y crono), menú con `logo` (Jugar / Highscores / Ajustes / Salir), pausa con ESC (Continuar / Ajustes / Salir sin guardar), Highscores, Ajustes (volumen música/efectos, pantalla completa, brillo, filtro, escala al reiniciar) | Todas las pantallas del GDD | 0:40 |
| **H6** | Pulido | Música por escena y jingles, efectos en todos los eventos, temblor al disparar o recibir daño, destello blanco en los fantasmas golpeados, equilibrado en `config.py` (velocidades, cadencias) | Se siente como un juego | 0:30 |
| **H7** | Entrega | Workflow **build** de GitHub Actions (web + Windows/macOS/Linux), probar el HTML servido en local y un ejecutable en una carpeta limpia, capturas y texto de la entrega con los créditos de `ASSETS.md` | **Entregado** | 0:30 |

**Total realista: unas 5 h** (4 h 20 min de hitos más margen para las pruebas de Mario).
Optimista: 4 h. Pesimista: 6,5 h, sobre todo si se atascan la IA (H2) o la escena final (H4).

Puntos de control: a las **2 h** debería estar H2. Si no lo está, aplica los recortes 1-3 ya.
A las **3,5 h**, H4 (juego completo). A partir de ahí solo se añade lo que quepa antes de H7.
**H7 nunca se recorta.**

El orden pone el juego completo (H4) antes que los menús bonitos (H5) a propósito:
si falta tiempo, un juego entero con menús simples puntúa más que unos menús completos con el juego a medias.

## Lista de recortes (por este orden)

1. Filtro de pantalla y brillo en ajustes (se quedan volumen y pantalla completa).
2. Escala de ventana en ajustes.
3. Minimapa de la Platalinterna → radio de visión 30 durante 2 s.
4. Animación de apertura de salidas → aparecen abiertas directamente.
5. Bonus de precisión en la puntuación.
6. Pulido de H6 más allá de la música y los efectos básicos.

Esto no se recorta nunca: los 3 niveles, papá, Game Over con highscore y la web o el ejecutable.

## Prompts para el agente

**Primera sesión (H0 + H1 juntos):**

> Lee `AGENTS.md`, `docs/GDD_ADDENDUM.md`, `docs/PLAN.md` y `ASSETS.md`. Implementa los hitos **H0 y H1** del plan
> con la estructura de ficheros indicada. Usa `assets/loader.py::Assets` para todo lo gráfico y el audio, y
> `tools/mockup.py` como referencia de laberinto, niebla y HUD. Pon todos los números en `game/config.py`.
> Comprueba que `uv run main.py` arranca sin errores, haz commit en `main` con el tag `h1` y dime qué tengo que probar.

**Siguientes sesiones (cambia el hito):**

> Sigue `docs/PLAN.md`: implementa el hito **H2** completo. No rompas lo anterior. Mantén los números en `config.py`.
> Comprueba que arranca, haz commit en `main` con el tag `h2` y dime en 5 líneas qué probar y qué has dejado fuera.

**Si algo se rompe:**

> Al probar H3 pasa esto: <qué ves>. Arréglalo sin tocar lo que no esté relacionado. Si en 20 min no está,
> vuelve al tag `h2` y propón un recorte.
