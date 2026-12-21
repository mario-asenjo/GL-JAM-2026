"""Papa: aparece en la escena final, atraviesa muros hacia el jugador a BOSS_SPEED, invulnerable.
Dibujo: boss0/boss1 alternando, escala BOSS_SCALE (128x128). Al recibir golpes: hit_spark, sin dano."""
from __future__ import annotations


class Boss:
    def __init__(self, cell: tuple[int, int]):
        raise NotImplementedError

    def update(self, player, events) -> None:
        raise NotImplementedError

    def touches(self, player) -> bool:
        raise NotImplementedError

    def draw(self, assets, camera) -> None:
        raise NotImplementedError
