"""Módulo de Inteligência Artificial do Inimigo baseada em Knapsack 0/1."""

from .enemy_ai import (
    compute_enemy_action_value,
    create_enemy_action_pool,
    plan_enemy_turn,
)

__all__ = [
    "compute_enemy_action_value",
    "create_enemy_action_pool",
    "plan_enemy_turn",
]
