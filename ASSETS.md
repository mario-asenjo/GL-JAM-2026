# Assets de Pac4Dead 67

Todo lo que hay en `assets/` es **original** y se genera con código (`tools/`), salvo la fuente
PixelMplus (licencia M+, libre). No hay sprites, música ni sonidos copiados de juegos comerciales:
los niveles y la música están *inspirados* en el ambiente de los clásicos, no los copian.

![nivel 1](assets/preview/mockup_lvl1.png)

## Cómo usarlos en pyxel

```python
import pyxel
from assets.loader import Assets

pyxel.init(512, 384, title="Pac4Dead 67", fps=30, quit_key=pyxel.KEY_NONE)  # ESC lo gestiona el juego
A = Assets()                       # paleta + pac4dead.pyxres + fuentes + música + efectos

A.blt(x, y, "player_ak_blue_u1")   # sprite por nombre (colkey 0 = transparente)
A.blt(x, y, "boss1", scale=2.0)    # papá a 128x128
A.play_music("level1")             # canal 0, OGG en bucle (PCM)
A.sfx("shoot_ak")                  # canales 1-3, MML
A.text(x, y, "¿Pensabas que podías escapar de papá...?", 30, big=True, border=1)
hud_title = A.music_title()        # "Laberinto Podrido"
```

`assets/atlas.json` tiene `nombre -> {bank, u, v, w, h}` por si preferís `pyxel.blt` directo.

## Especificación técnica (fijada)

| Cosa | Valor |
|---|---|
| Resolución lógica | 512x384 (4:3), 30 fps |
| Celda / tile | 16x16 px |
| Visión | radio 10 celdas → 21x21 celdas = 336 px, centrado en el jugador |
| Paleta | 32 colores, `assets/palette.pyxpal`; el **color 0 es transparente** |
| Bancos | 0: jugador + fantasmas · 1: tiles, objetos, efectos, HUD · 2: boss y logo |
| Fuentes | `PixelMplus10` (HUD) y `PixelMplus12` (títulos); tienen ¿ ¡ á é í ó ú ñ |
| Música | OGG mono 22,05 kHz en `assets/audio/music/`, canal 0 |
| Efectos | MML en `assets/audio/audio.json`, canales 1-3 (escucha previa en `.wav`) |

## Catálogo de nombres

Direcciones: `r` derecha, `l` izquierda, `u` arriba, `d` abajo. Frames: `0..2` jugador, `0..1` fantasmas.

| Asset del GDD | Nombre(s) |
|---|---|
| Usuario (pac zombi) | `player_{r,l,u,d}{0,1,2}` (boca abierta → cerrada) |
| Usuario con escudo (azul) | `player_blue_{dir}{f}` |
| Usuario con AK / Glock / bate | `player_ak_{dir}{f}`, `player_glock_…`, `player_bat_…` |
| … y con escudo | `player_ak_blue_{dir}{f}`, `player_glock_blue_…`, `player_bat_blue_…` |
| Muerte del jugador | `player_death0..5` |
| Fantasmas zombi (8 colores) | `ghost_{red,pink,cyan,orange,lime,purple,blue,bone}_{dir}{0,1}` |
| Muerte de fantasma | `ghost_death0..3` · impacto: `hit_spark` · daño: parpadeo con `pyxel.pal(c, 31)` |
| Platalinterna | `fruit_platalinterna` (medio plátano, medio rayo) |
| Framvida | `fruit_framvida` (corazón de frambuesa con palito) |
| Nuezcoraza | `fruit_nuezcoraza` (nuez azul) |
| Armas en el suelo / HUD | `weapon_ak`, `weapon_glock`, `weapon_bat` |
| Munición (pack de 4) | `ammo_pack` |
| Proyectil / fogonazo / batazo | `bullet_h`, `bullet_v`, `muzzle_flash`, `bat_swing0..2` |
| Tiles por nivel (`lvl1` laberinto neón podrido, `lvl2` cementerio gótico, `lvl3` ciudad en ruinas) | `lvlN_floor0..2`, `lvlN_wall`, `lvlN_wall_front` (muro con suelo debajo), `lvlN_deco0..2` |
| Salidas | `lvlN_exit_hint` (muro sospechoso), `lvlN_exit_open0..2` (se abre), `lvlN_exit` (abierta) |
| Puertas que se cierran (final) | `lvlN_gate` |
| Jefe final "papá" | `boss0` (quieto), `boss1` (rugido), 64x64 → dibujar con `scale=2` |
| HUD | `hud_heart`, `hud_heart_empty`, `hud_heart_rotten`, `hud_shield`, `hud_bullet`, `hud_skull`, `hud_note` |
| Menús | `logo` (208x48), `ui_frame` (9-slice 24x24), `ui_cursor`, `ui_arrow_l/r`, `ui_crosshair` |

## Música y efectos

| id | Título (HUD) | Uso |
|---|---|---|
| `menu` | Pac4Dead 67 - Tema principal | menú, highscores, ajustes |
| `level1` | Laberinto Podrido | nivel 1 (arcade) |
| `level2` | Turno de Noche en el Cementerio | nivel 2 (gótico) |
| `level3` | Neon y Necrosis | nivel 3 (ciudad) |
| `boss` | Papa Ha Llegado | aparición del jefe (épica) |
| `level_start`, `level_clear`, `boss_reveal`, `game_over` | jingles sin bucle | transiciones |

Efectos: `shoot_ak`, `shoot_glock`, `shoot_empty`, `bat_swing`, `bat_hit`, `bullet_hit_wall`, `enemy_hit`,
`enemy_die`, `enemy_alert`, `player_hurt`, `player_die`, `shield_block`, `pickup_weapon`, `pickup_ammo`,
`pickup_fruit`, `use_platalinterna`, `use_framvida`, `use_nuezcoraza`, `doors_open`, `gate_close`,
`boss_roar`, `screen_shake`, `menu_move`, `menu_select`, `menu_back`, `text_blip`, `name_letter`, `highscore`.

La música de los juegos originales (Pac-Man, Ghosts'n Goblins, Street Fighter, RoboCop…) tiene copyright y
no se puede meter en una entrega pública. Las pistas están compuestas con el generador de pyxel
(`pyxel.gen_bgm`) más jingles escritos a mano. Para cambiar una pista, edita `GEN_TRACKS` o `JINGLES`
en `tools/build_audio.py` (preset, semilla…) y regenera.

### Alternativa: música pública CC0 (OpenGameArt)

`Assets(music_set="cc0")` cambia la música por pistas de **Juhani Junkala**, con licencia CC0 (se pueden usar
para cualquier cosa y no hace falta citarlas, aunque lo citamos). Los ids son los mismos y el HUD muestra el
nombre real de la pista. Los efectos no cambian.

| id | Pista CC0 | Fuente |
|---|---|---|
| `menu` | Title Screen | [5 Chiptunes (Action)](https://opengameart.org/content/5-chiptunes-action) |
| `level1` / `level2` / `level3` | Level 1 / Level 2 / Level 3 | ídem |
| `game_over` | Ending | ídem |
| `boss` | Epic Boss Battle (bucle perfecto) | [Boss Battle Music](https://opengameart.org/content/boss-battle-music) |

Pixabay bloquea las descargas automáticas, así que de ahí no se ha bajado nada.

## Regenerar

```bash
uv sync                          # instala pyxel + pillow/numpy/pyinstaller
uv run tools/build_assets.py     # PNGs, hojas, atlas.json, paleta, previews
uv run tools/build_pyxres.py     # assets/pac4dead.pyxres
uv run tools/build_audio.py      # música OGG + efectos (necesita ffmpeg)
uv run tools/mockup.py           # maquetas en assets/preview/
uv run tools/gallery.py          # visor: ver sprites y escuchar audio (A/D, W/S, ENTER)
```

Para retocar un sprite a mano: edita el ASCII o la función en `tools/build_assets.py` y regenera
(no edites el `.pyxres` con `pyxel edit` o lo pisará el siguiente build).

## Licencias y procedencia

| Asset | Origen | Licencia |
|---|---|---|
| Sprites, tiles, boss, logo, HUD | Originales, generados por `tools/build_assets.py` (hechos con IA, Claude) | del equipo |
| Música y efectos | Originales: `pyxel.gen_bgm` + MML a mano en `tools/build_audio.py` (hechos con IA, Claude) | del equipo |
| `assets/audio/music_cc0/*.ogg` | Juhani Junkala vía OpenGameArt (convertidos a OGG mono 22 kHz) | CC0 (`assets/audio/music_cc0/LICENSE_CC0_Juhani_Junkala.txt`) |
| `assets/fonts/PixelMplus*.ttf` | PixelMplus (itouhiro), basada en M+ FONTS | M+ FONT LICENSE, uso libre (`assets/fonts/LICENSE_PixelMplus_M+FONT.txt`) |
| Motor | [pyxel](https://github.com/kitao/pyxel) 3.0.8 | MIT |
