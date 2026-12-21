"""Fantasma zombi: posicion por celdas, vida, estado (PATROL / CHASE / FROZEN / STUNNED / DYING).

Dibujo: sprites.ghost(color, dir, frame); destello blanco 2 frames al recibir dano
(pyxel.pal(c, 31) para todos los colores); al morir ghost_death0..3 y desaparece.
La logica de decision esta en systems/ai.py.
"""
from __future__ import annotations


class Ghost:
    def __init__(self, cell: tuple[int, int], color: str, hp: int):
        raise NotImplementedError

    @property
    def alive(self) -> bool:
        raise NotImplementedError

    def damage(self, n: int, events, knockback: tuple[int, int] | None = None, level=None) -> None:
        """Resta vida; con knockback=(dx,dy) lo empuja hasta cfg.knockback celdas (para en muro) y lo
        aturde GHOST_STUN_SEC. Emite Ev.ENEMY_HIT o Ev.ENEMY_KILLED."""
        raise NotImplementedError

    def draw(self, assets, camera) -> None:
        raise NotImplementedError
