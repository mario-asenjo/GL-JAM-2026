# Pac4Dead 67 — Puntos sueltos del GDD (propuesta)

Cosas que el GDD no fija. **Estado: cerrado (21-12-2026).** Mario confirmó los puntos que estaban
abiertos (✅). Lo demás es la propuesta por defecto y se implementa así.

Decisiones confirmadas: mapas 25/31/35 con DFS · enemigos 4/6/8 · Q cambia de fruta y E la usa ·
+100 por llegar a papá · ajustes con escala al reiniciar, pantalla completa/ventana, brillo, volumen y filtro.
La música queda con las dos opciones (propia y CC0) hasta que se elija: `Assets(music_set=...)`.

## 1. Técnico

| Tema | Propuesta |
|---|---|
| Resolución | 512x384 lógica, 30 fps, `display_scale` automático (≈ x2) |
| Celda | 16 px. Mapa centrado en el jugador (cámara le sigue celda a celda con interpolación) |
| ESC | `pyxel.init(..., quit_key=pyxel.KEY_NONE)`: ESC abre el menú de pausa, no cierra el juego |
| Tamaños de mapa | El laberinto por DFS necesita lados **impares**: 25x25, **31x31** (en vez de 30) y 35x35 ✅ |
| Generación | *Recursive backtracker* iterativo (DFS con pila) + quitar ~10 % de muros sueltos para crear bucles (sin bucles los fantasmas te encierran en callejones). 35x35 se genera en < 5 ms. Hay una implementación de 25 líneas en `tools/mockup.py::maze` |
| Visión | Círculo de radio 10 celdas (distancia euclídea) con borde tramado (`pyxel.dither`). Las paredes NO tapan la visión (sin raycast, por tiempo) |
| Movimiento | Por celdas con interpolación. Jugador 6 celdas/s, fantasma patrullando 3 celdas/s, persiguiendo 4,5 (sube 0,5 por nivel) |

## 2. Combate

| Tema | Propuesta |
|---|---|
| Dirección de ataque | Hacia donde mira el jugador (última tecla WASD). Enter o clic izquierdo disparan en esa dirección (el ratón no apunta) |
| Disparo | *Hitscan* en línea recta por la fila/columna: alcance 4 celdas (AK), 2 (Glock). Se para en el primer muro o fantasma. Se dibuja una bala rápida solo como efecto |
| Cadencia | AK 4 disparos/s, Glock 2/s, bate 1,5 golpes/s |
| Bate | Golpea la celda contigua; empuja al fantasma 3 celdas hacia atrás (se para si choca con un muro) y lo aturde 0,5 s |
| Vida enemigos ✅ | Nivel 1: 2 · Nivel 2: 2 · Nivel 3: 1 (cambiado tras probarlo: Glock 2 tiros, bate 1 golpe) |
| Nº de enemigos | Nivel 1: 4 · Nivel 2: 6 · Nivel 3: 8 ✅ |
| Munición | El ejemplo del GDD dice: arma con **las balas justas** para matar a todos y **otras tantas** repartidas en packs de 4. Nivel 1: 4×2 = 8 en el arma + 2 packs. Nivel 2: 6×2 = 12 en el arma + 3 packs |
| Contacto fantasma | −1 vida, 1 s de invencibilidad (parpadeo) y el fantasma se queda quieto 1 s |

## 3. Enemigos

- Aparecen en las 4 esquinas (repartidos 2 por esquina si hay más de 4).
- **Patrulla:** en cada cruce eligen una dirección al azar, sin dar media vuelta salvo en callejones.
- **Persecución:** empiezan a perseguir si el jugador está a ≤ 12 celdas (euclídea) y dejan de hacerlo a > 16.
  Siguiente paso con BFS sobre la rejilla (35x35 = 1.225 celdas, trivial cada medio segundo).
- Al empezar a perseguir suena `enemy_alert` (aviso de que hay algo fuera de tu visión).

## 4. Objetos y frutas

| Tema | Propuesta |
|---|---|
| Colocación | Aleatoria en celdas de suelo. El arma, a más de la mitad de la distancia máxima (BFS) desde la salida del jugador. Nada en las esquinas de aparición |
| Inventario de frutas ✅ | **Q cambia la fruta seleccionada** y E la usa |
| Platalinterna | Durante 2 s se muestra un minimapa del nivel entero (8 px por celda: 35x35 = 280 px, cabe), con jugador, fantasmas y objetos |
| Framvida | +1 vida hasta el máximo de 3. Si tienes la vida llena, no se gasta |
| Nuezcoraza | Solo en el nivel 2. El escudo dura hasta que absorbe 1 golpe y se mantiene entre niveles. Bloquear no cuenta como hit para la puntuación |
| Vidas entre niveles | Se conservan (empiezas el nivel 1 con 1 de 3) |

## 5. Progresión y final

- Muertos todos los fantasmas: suena `level_clear`, se abren **2 muros del borde** al azar (que tengan suelo al lado)
  con la animación `exit_open0..2`. Pisar una salida = siguiente nivel.
- Nivel 3: al llegar a ≤ 4 celdas de cualquier salida, las dos se convierten en `gate` (`gate_close`), se para la
  música, sale el texto *"¿Pensabas que podías escapar de papá...?"* letra a letra (`text_blip`), a los 2 s
  aparece papá (`boss_reveal` + `boss_roar` + temblor de pantalla con `pyxel.camera`) y suena `boss`.
  Papá avanza hacia el jugador atravesando muros; los golpes le hacen `hit_spark` pero no le hacen daño.
  Al tocarte: muerte → Game Over con nombre.
- ✅ Llegar a papá es el "final verdadero": **+100 puntos**.

## 6. Puntuación (fórmula concreta)

Por nivel:

```
base       = 10 * fantasmas_matados
precision  = round(base * impactos / disparos)   # 0 si no has disparado; en el nivel 3 (bate) no aplica
mult_tiempo = 1.5 si t <= 3 min, 1.25 si t <= 5 min, 1.0 si no     # el GDD no dice nada de < 2 min: cuenta como 1.5
nivel      = round((base + precision) * mult_tiempo)
```

Total = suma de niveles + 100 si llegas a papá − 5 × golpes recibidos (los bloqueados por el escudo no cuentan), mínimo 0.

## 7. Escenas

| Escena | Propuesta |
|---|---|
| Menú principal | Logo (`logo`) + Jugar / Highscores / Ajustes / Salir. W/S o ratón, Enter/clic para elegir |
| Pausa (ESC) | Continuar / Ajustes / Salir al menú. Salir así no guarda puntuación |
| Ajustes ✅ | pyxel no deja cambiar el tamaño de ventana en marcha ni tiene modo *borderless*. Propuesta: **Escala** x1-x4 (se aplica al reiniciar, guardada en ajustes), **Pantalla completa / Ventana** (`pyxel.fullscreen`), **Brillo** (se reescala `pyxel.colors` en caliente), **Volumen** música y efectos (`Assets.set_volume`), **Filtro** nítido/suave/retro (`pyxel.screen_mode`) |
| Highscores | Top 10 en JSON en `pyxel.user_data_dir("GlitchLabs", "Pac4Dead67")/highscores.json` (en la web, `localStorage` vía el mismo API) |
| Game Over | Texto + caja para nombre (3-10 caracteres A-Z/0-9, `pyxel.input_text` o teclas). Enter guarda, ESC vuelve sin guardar |

## 8. HUD (ver `assets/preview/mockup_*.png`)

- Abajo a la izquierda, de arriba a abajo: frutas que tienes (la seleccionada con marco), vidas (3 huecos) + escudo al lado, arma + balas.
- Arriba a la derecha: `NIVEL n/3`, calavera × fantasmas que quedan, nota + título de la canción.
- Arriba a la izquierda: puntuación provisional y cronómetro.

## 9. Empaquetado (para que funcione en ordenadores sin Python)

1. **Desarrollo:** `uv run main.py` (uv instala Python y pyxel solo).
2. **Web (recomendado para la jam):** `uv run pyxel package . main.py` → `pac4dead67.pyxapp`, y
   `uv run pyxel app2html pac4dead67.pyxapp` → un `.html` autocontenido que se juega en el navegador
   (probarlo servido con `python -m http.server`, no con `file://`).
3. **Ejecutable nativo:** `uv run pyinstaller --onefile --windowed --add-data "assets:assets" main.py`
   (en Windows `--add-data "assets;assets"`). Hay que compilarlo en cada sistema; el workflow
   `.github/workflows/build.yml` lo hace para Windows, macOS y Linux al lanzar una *release* o a mano.
   Probado aquí en Linux: el ejecutable carga todos los assets desde una carpeta limpia.
