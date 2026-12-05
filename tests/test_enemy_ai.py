"""Testes unitários para a IA do inimigo baseada em Knapsack 0/1."""

import random
import unittest

from knapsack_tactics.ai.enemy_ai import (
    compute_enemy_action_value,
    plan_enemy_turn,
)
from knapsack_tactics.models.entities import EnemyAction, EnemyState, PlayerState


class TestEnemyAI(unittest.TestCase):
    def test_enemy_intent_respects_energy_budget(self) -> None:
        enemy = EnemyState(hp=45, max_hp=45, energy_budget=4)
        player = PlayerState(hp=30, max_hp=30)
        intent = plan_enemy_turn(enemy, player, rng=random.Random(42))

        self.assertLessEqual(intent.total_cost, enemy.energy_budget)
        self.assertEqual(len(intent.actions), len(set(intent.actions)))

    def test_low_enemy_hp_boosts_heal_value(self) -> None:
        heal = EnemyAction("Fôlego Sombrio", "heal", amount=5, cost=2, base_value=4)
        player = PlayerState(hp=30, max_hp=30)

        healthy_enemy = EnemyState(hp=45, max_hp=45)
        wounded_enemy = EnemyState(hp=20, max_hp=45)

        self.assertGreater(
            compute_enemy_action_value(heal, wounded_enemy, player),
            compute_enemy_action_value(heal, healthy_enemy, player),
        )


if __name__ == "__main__":
    unittest.main()
