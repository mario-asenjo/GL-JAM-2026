"""Pasan ya: comprueban que config y assets son coherentes con el addendum."""
import json

from conftest import ROOT
from game import config as C
from game.assets import sprites


def test_level_numbers():
    assert [l.size for l in C.LEVELS] == [25, 31, 35]
    assert all(l.size % 2 == 1 for l in C.LEVELS)
    assert [l.enemies for l in C.LEVELS] == [4, 6, 8]
    assert [l.enemy_hp for l in C.LEVELS] == [2, 4, 4]
    assert [l.weapon for l in C.LEVELS] == ["ak", "glock", "bat"]
    assert [l.weapon_range for l in C.LEVELS] == [4, 2, 1]
    l1, l2, l3 = C.LEVELS
    assert (l1.ammo_in_weapon, l1.ammo_packs) == (8, 2)
    assert (l2.ammo_in_weapon, l2.ammo_packs) == (24, 6)
    assert (l3.ammo_in_weapon, l3.ammo_packs) == (0, 0)
    assert "nuezcoraza" in l2.fruits and "nuezcoraza" not in l1.fruits + l3.fruits


def test_every_sprite_name_exists():
    atlas = json.loads((ROOT / "assets/atlas.json").read_text())["sprites"]
    names = []
    for d in sprites.DIR_NAMES:
        for f in range(3):
            for w in (None, "ak", "glock", "bat"):
                for sh in (False, True):
                    names.append(sprites.player(d, f, w, sh))
        for c in sprites.GHOST_COLORS:
            names += [sprites.ghost(c, d, 0), sprites.ghost(c, d, 1)]
    for lvl in (1, 2, 3):
        for k in ["floor0", "floor1", "floor2", "wall", "wall_front", "deco0", "deco1", "deco2",
                  "exit_hint", "exit_open0", "exit_open1", "exit_open2", "exit", "gate"]:
            names.append(sprites.tile(lvl, k))
    names += list(sprites.FRUITS.values()) + list(sprites.WEAPONS.values())
    names += ["ammo_pack", "bullet_h", "bullet_v", "muzzle_flash", "hit_spark", "boss0", "boss1", "logo",
              "ui_frame", "ui_cursor", "ui_arrow_l", "ui_arrow_r", "hud_heart", "hud_heart_empty",
              "hud_shield", "hud_bullet", "hud_skull", "hud_note"]
    names += [f"player_death{i}" for i in range(6)] + [f"ghost_death{i}" for i in range(4)]
    names += [f"bat_swing{i}" for i in range(3)]
    missing = [n for n in names if n not in atlas]
    assert not missing, missing


def test_audio_files_exist():
    audio = json.loads((ROOT / "assets/audio/audio.json").read_text(encoding="utf-8"))
    for group in ("music", "music_cc0"):
        for m in audio[group].values():
            assert (ROOT / "assets/audio" / m["file"]).exists(), m["file"]
    for lvl in C.LEVELS:
        assert lvl.music in audio["music"]
    assert {"menu", "boss", "game_over", "level_start", "level_clear", "boss_reveal"} <= set(audio["music"])
