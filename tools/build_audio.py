# /// script
# requires-python = ">=3.11"
# dependencies = ["pyxel>=3.0"]
# ///
"""Genera la musica (OGG para PCM) y los efectos (MML) de Pac4Dead 67.

    uv run tools/build_audio.py        # necesita ffmpeg en el PATH para los .ogg

Toda la musica es ORIGINAL: compuesta con el generador de pyxel (pyxel.gen_bgm)
eligiendo preset/instrumentacion/semilla para cada nivel, mas temas cortos
escritos a mano en MML. Nada esta copiado de los juegos clasicos (copyright).

Salida:
    assets/audio/music/<id>.ogg   bucles mono 22.05 kHz (pyxel.sounds[n].pcm)
    assets/audio/sfx/<id>.wav     escucha previa de cada efecto
    assets/audio/audio.json       titulos, ficheros, MML de musica y efectos
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pyxel

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "audio"

# id: (titulo mostrado en el HUD, preset, transp, instr, semillas)
GEN_TRACKS = {
    "menu": ("Pac4Dead 67 - Tema principal", 0, -2, 3, [67, 68]),
    "level1": ("Laberinto Podrido", 4, 0, 3, [404, 405]),
    "level2": ("Turno de Noche en el Cementerio", 2, -3, 0, [1313, 1314]),
    "level3": ("Neon y Necrosis", 6, -1, 3, [1987, 1988]),
    "boss": ("Papa Ha Llegado", 7, -5, 3, [666, 667]),
}

# Temas cortos escritos a mano (no se repiten): {id: (titulo, [mml por canal])}
JINGLES = {
    "level_start": ("Jingle inicio de nivel", [
        "T150 Q90 @1 V100 L16 O4 C E G >C< R G >C E G4 R8",
        "T150 Q90 @2 V70 L16 O3 C R C R C R C R E4 R8",
        "T150 Q60 @3 V60 L16 O5 C R C R C R C C C4 R8",
    ]),
    "level_clear": ("Jingle puertas abiertas", [
        "T140 Q90 @1 V100 L8 O4 G >C E G E C< G2",
        "T140 Q90 @0 V90 L8 O3 C G >C E C< G C2",
    ]),
    "game_over": ("Game Over", [
        "T80 Q95 @1 V100 L8 O4 G F# F E- D C <B4. R8 >C2",
        "T80 Q95 @0 V100 L4 O2 G G- F E- D2 C2",
        "T80 Q80 @3 V40 L2 O2 C R C R",
    ]),
    "boss_reveal": ("Papa aparece", [
        "T60 Q100 @2 V120 @VIB1{0,6,60} L1 O1 C & C",
        "T60 Q100 @0 V127 L2 O1 C C- C C-",
        "T60 Q100 @3 V100 @ENV1{127,96,40,96,0} L1 O1 C C",
    ]),
}

# Alternativa CC0 (OpenGameArt, Juhani Junkala). Ficheros ya convertidos en assets/audio/music_cc0/.
# Fuentes: https://opengameart.org/content/5-chiptunes-action y https://opengameart.org/content/boss-battle-music
CC0_TRACKS = {
    "menu": ("Juhani Junkala - Title Screen", True),
    "level1": ("Juhani Junkala - Level 1", True),
    "level2": ("Juhani Junkala - Level 2", True),
    "level3": ("Juhani Junkala - Level 3", True),
    "boss": ("Juhani Junkala - Epic Boss Battle", True),
    "game_over": ("Juhani Junkala - Ending", False),
}

# Efectos (un canal cada uno). Formato MML de pyxel 3.
SFX = {
    "shoot_ak": "T240 Q100 @3 V120 L64 O6 C O5 G O4 C",
    "shoot_glock": "T240 Q100 @3 V127 L32 O5 C @1 V90 O3 C",
    "shoot_empty": "T240 Q50 @1 V50 L64 O7 C R C",
    "bat_swing": "T240 Q100 @3 V90 @GLI1{1200,16} L16 O4 C",
    "bat_hit": "T240 Q100 @1 V127 @GLI1{600,12} L32 O2 C @3 V120 O3 C",
    "bullet_hit_wall": "T240 Q100 @3 V70 L64 O7 C O6 C",
    "enemy_hit": "T240 Q100 @2 V110 L64 O5 C <G >C <C",
    "enemy_die": "T200 Q100 @2 V120 @GLI1{-1500,36} L8 O4 C @3 V90 L16 O3 C",
    "enemy_alert": "T200 Q90 @2 V70 L32 O5 C R C R",
    "player_hurt": "T200 Q100 @1 V127 @GLI1{900,10} L16 O3 C <G <C",
    "player_die": "T120 Q100 @1 V120 @GLI1{2400,96} L2 O3 C @3 V90 L8 O2 C",
    "shield_block": "T240 Q100 @0 V127 L64 O6 C >C <C >C <C",
    "pickup_weapon": "T200 Q90 @1 V110 L32 O4 C E G >C E G",
    "pickup_ammo": "T240 Q90 @1 V100 L64 O5 C G >C",
    "pickup_fruit": "T220 Q90 @2 V110 L32 O5 E G B >E",
    "use_platalinterna": "T200 Q100 @2 V110 @VIB1{0,3,80} L16 O6 C E G >C",
    "use_framvida": "T180 Q90 @0 V127 L16 O5 C E G >C <G >C4",
    "use_nuezcoraza": "T180 Q90 @1 V110 L16 O3 G B >D G >D4",
    "doors_open": "T120 Q100 @3 V120 @ENV1{127,48,60,48,0} L4 O2 C @1 V100 L16 O3 C <G <C",
    "gate_close": "T120 Q100 @3 V127 L4 O1 C @1 V127 L8 O1 C",
    "boss_roar": "T60 Q100 @3 V127 @VIB1{0,2,400} L1 O1 C",
    "screen_shake": "T60 Q100 @3 V100 @ENV1{127,192,0} L1 O0 C",
    "menu_move": "T240 Q60 @1 V60 L64 O6 C",
    "menu_select": "T240 Q90 @1 V90 L32 O5 C G >C",
    "menu_back": "T240 Q90 @1 V80 L32 O5 G C",
    "text_blip": "T240 Q40 @2 V40 L64 O6 C",
    "name_letter": "T240 Q60 @2 V60 L64 O6 E",
    "highscore": "T160 Q90 @1 V110 L16 O5 C E G >C <G >C E G >C4",
}


def render_tracks(tmp: Path, ffmpeg: str | None):
    music_meta = {}
    for tid, (title, preset, transp, instr, seeds) in GEN_TRACKS.items():
        parts = []
        mmls = []
        for k, seed in enumerate(seeds):
            mml = pyxel.gen_bgm(preset, transp, instr, seed)
            mmls.append(mml)
            for ch, code in enumerate(mml):
                pyxel.sounds[ch].mml(code)
            for ch in range(len(mml), 4):
                pyxel.sounds[ch].mml("R1")
            sec = max(pyxel.sounds[ch].total_sec() for ch in range(len(mml)))
            pyxel.musics[0].set([0], [1], [2], [3])
            wav = tmp / f"{tid}_{k}.wav"
            pyxel.musics[0].save(str(wav), sec)
            parts.append(wav)
        music_meta[tid] = {"title": title, "file": f"music/{tid}.ogg", "loop": True,
                           "gen_bgm": {"preset": preset, "transp": transp, "instr": instr, "seeds": seeds},
                           "mml": mmls}
        if ffmpeg:
            lst = tmp / f"{tid}.txt"
            lst.write_text("".join(f"file '{p}'\n" for p in parts))
            subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                            "-af", "loudnorm=I=-16:TP=-1.5", "-ac", "1", "-ar", "22050", "-c:a", "libvorbis", "-q:a", "4",
                            str(OUT / "music" / f"{tid}.ogg")], check=True)
    for jid, (title, chans) in JINGLES.items():
        for ch in range(4):
            pyxel.sounds[ch].mml(chans[ch] if ch < len(chans) else "R1")
        sec = max(pyxel.sounds[ch].total_sec() for ch in range(len(chans))) + 0.3
        pyxel.musics[0].set([0], [1], [2], [3])
        wav = tmp / f"{jid}.wav"
        pyxel.musics[0].save(str(wav), sec)
        music_meta[jid] = {"title": title, "file": f"music/{jid}.ogg", "loop": False, "mml": [chans]}
        if ffmpeg:
            subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(wav), "-af", "loudnorm=I=-16:TP=-1.5", "-ac", "1", "-ar", "22050",
                            "-c:a", "libvorbis", "-q:a", "4", str(OUT / "music" / f"{jid}.ogg")], check=True)
    return music_meta


def render_sfx():
    meta = {}
    for sid, code in SFX.items():
        snd = pyxel.sounds[10]
        snd.mml(code)
        sec = snd.total_sec() + 0.05
        snd.save(str(OUT / "sfx" / f"{sid}.wav"), sec)
        meta[sid] = {"mml": code, "file": f"sfx/{sid}.wav", "sec": round(sec, 3)}
    return meta


def main():
    pyxel.init(32, 32, headless=True)
    (OUT / "music").mkdir(parents=True, exist_ok=True)
    (OUT / "sfx").mkdir(parents=True, exist_ok=True)
    tmp = ROOT / ".audio_tmp"
    tmp.mkdir(exist_ok=True)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("AVISO: sin ffmpeg no se generan los .ogg (solo audio.json)")
    music = render_tracks(tmp, ffmpeg)
    sfx = render_sfx()
    cc0 = {k: {"title": t, "file": f"music_cc0/{k}.ogg", "loop": lp, "license": "CC0"}
           for k, (t, lp) in CC0_TRACKS.items() if (OUT / "music_cc0" / f"{k}.ogg").exists()}
    (OUT / "audio.json").write_text(json.dumps({"music": music, "music_cc0": cc0, "sfx": sfx}, indent=1, ensure_ascii=False))
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"{len(music)} pistas, {len(sfx)} efectos -> {OUT}")


if __name__ == "__main__":
    main()
