"""TODOS los numeros del juego. Equilibrar = tocar solo este fichero (docs/GDD_ADDENDUM.md)."""
from __future__ import annotations

from dataclasses import dataclass

# --- pantalla -------------------------------------------------------------
TITLE = "Pac4Dead 67"
DEBUG = False                   # atajos F1 limpiar nivel, F2 ir a salida, F3 +vida
SCREEN_W, SCREEN_H = 512, 384
FPS = 30
TILE = 16
VISION_RADIUS = 10              # celdas (euclidea)
VISION_RADIUS_FLASH = 30        # recorte de la Platalinterna si no hay minimapa
MINIMAP_CELL = 8                # px por celda en el minimapa de la Platalinterna

# --- jugador --------------------------------------------------------------
PLAYER_SPEED = 6.0              # celdas/s
PLAYER_MAX_LIVES = 3
PLAYER_START_LIVES = 1
INVULNERABLE_SEC = 1.0
BLINK_PERIOD_FRAMES = 3
MOUTH_ANIM_FRAMES = 4           # frames de juego por frame de boca

# --- enemigos -------------------------------------------------------------
CHASE_START = 8                 # celdas: empieza a perseguir (dentro de la vision: se ve venir)
CHASE_STOP = 12                 # celdas: deja de perseguir
CHASE_REPATH_SEC = 0.5
GHOST_FREEZE_AFTER_HIT_SEC = 1.0
GHOST_STUN_SEC = 0.5            # tras batazo
GHOST_ANIM_FRAMES = 8
GHOST_WAKE_SEC = 4.0            # salen de la tumba tras la intro (da tiempo a orientarse)
CHASE_MISTAKE = 0.25            # prob. de equivocarse en un cruce al perseguir (no son perfectos)
MAZE_LOOP_RATIO = 0.10          # % de muros extra que se quitan para crear bucles


@dataclass(frozen=True)
class LevelCfg:
    n: int
    size: int                   # lado del laberinto (impar)
    enemies: int
    enemy_hp: int
    weapon: str                 # "ak" | "glock" | "bat"
    weapon_range: int           # celdas (1 = contigua)
    fire_rate: float            # ataques/s
    damage: int
    knockback: int              # celdas que empuja (bate)
    ghost_patrol_speed: float   # celdas/s
    ghost_chase_speed: float
    fruits: tuple[str, ...]     # frutas que aparecen en el nivel (1 de cada)
    music: str                  # id de Assets.music_meta

    @property
    def ammo_needed(self) -> int:
        """Balas justas para matar a todos (0 para el bate)."""
        return 0 if self.weapon == "bat" else self.enemies * -(-self.enemy_hp // self.damage)

    @property
    def ammo_in_weapon(self) -> int:
        return self.ammo_needed

    @property
    def ammo_packs(self) -> int:
        """Otras tantas balas repartidas en packs de AMMO_PACK."""
        return -(-self.ammo_needed // AMMO_PACK)


AMMO_PACK = 4

LEVELS = [
    LevelCfg(1, 25, 4, 2, "ak", 4, 4.0, 1, 0, 3.0, 4.5, ("platalinterna", "framvida"), "level1"),
    LevelCfg(2, 31, 6, 4, "glock", 2, 2.0, 1, 0, 3.0, 5.0, ("platalinterna", "framvida", "nuezcoraza"), "level2"),
    LevelCfg(3, 35, 8, 4, "bat", 1, 1.5, 1, 3, 3.0, 5.5, ("platalinterna", "framvida"), "level3"),
]

# --- salidas y final ------------------------------------------------------
EXITS_PER_LEVEL = 2
FINAL_TRIGGER_DIST = 4          # celdas a una salida del nivel 3
BOSS_TEXT = "¿Pensabas que podías escapar de papá...?"
BOSS_TEXT_CPS = 20              # caracteres/s
BOSS_DELAY_SEC = 2.0            # desde que termina el texto
BOSS_SPEED = 2.0                # celdas/s, atraviesa muros
BOSS_ACCEL = 0.35               # celdas/s cada segundo: acaba alcanzando al jugador
BOSS_SCALE = 2.0
SHAKE_BOSS = 4                  # px
SHAKE_HIT = 2
SHAKE_SHOT = 1

# --- puntuacion -----------------------------------------------------------
POINTS_PER_KILL = 10
POINTS_HIT_TAKEN = -5
POINTS_REACH_BOSS = 100
TIME_BONUS = [(180, 1.5), (300, 1.25)]   # (segundos maximos, multiplicador); si no, 1.0
HIGHSCORE_SLOTS = 10
NAME_MIN, NAME_MAX = 3, 10

# --- ajustes por defecto --------------------------------------------------
DEFAULT_SETTINGS = {
    "music_volume": 0.6,
    "sfx_volume": 0.5,
    "fullscreen": False,
    "brightness": 1.0,          # 0.5 .. 1.5
    "screen_mode": 0,           # 0 nitido, 1 suave, 2 retro
    "display_scale": 2,         # 1..4, se aplica al reiniciar
    "music_set": "cc0",         # "original" | "cc0"
    "shake": True,              # temblores de pantalla (accesibilidad)
}
SAVE_VENDOR, SAVE_APP = "GlitchLabs", "Pac4Dead67"
