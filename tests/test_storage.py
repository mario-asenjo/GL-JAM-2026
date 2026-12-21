"""Ajustes y highscores (game/data/storage.py)."""
from game import config as C
from game.data import storage as st


def test_settings_roundtrip_and_defaults(tmp_path):
    assert st.load_settings(tmp_path) == C.DEFAULT_SETTINGS
    s = dict(C.DEFAULT_SETTINGS, music_volume=0.2)
    st.save_settings(s, tmp_path)
    assert st.load_settings(tmp_path)["music_volume"] == 0.2


def test_corrupt_file_falls_back(tmp_path):
    (tmp_path / "settings.json").write_text("{nope")
    (tmp_path / "highscores.json").write_text("[[")
    assert st.load_settings(tmp_path) == C.DEFAULT_SETTINGS
    assert st.load_highscores(tmp_path) == []


def test_highscores_top10_sorted(tmp_path):
    for i in range(12):
        st.add_highscore(f"P{i:02d}", i * 10, 1, tmp_path)
    hs = st.load_highscores(tmp_path)
    assert len(hs) == C.HIGHSCORE_SLOTS
    assert [h["score"] for h in hs] == sorted((h["score"] for h in hs), reverse=True)
    assert hs[0]["name"] == "P11"
    assert not st.qualifies(5, hs) and st.qualifies(1000, hs)
