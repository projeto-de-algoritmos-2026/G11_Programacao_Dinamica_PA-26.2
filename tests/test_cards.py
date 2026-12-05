"""Testes unitários para cartas e cálculo de valor contextual."""

import unittest

from knapsack_tactics.game.cards import compute_turn_value, create_deck
from knapsack_tactics.models.entities import Card, EnemyState, PlayerState


class TestCards(unittest.TestCase):
    def test_shield_gets_bonus_against_heavy_attack(self) -> None:
        shield = Card("Postura Defensiva", "shield", amount=7, cost=2, base_value=5)
        player = PlayerState(hp=30, max_hp=30)
        enemy = EnemyState(hp=45, max_hp=45)

        normal_val = compute_turn_value(shield, player, enemy, enemy_intent_attack=4)
        heavy_val = compute_turn_value(shield, player, enemy, enemy_intent_attack=10)
        self.assertGreater(heavy_val, normal_val)

    def test_attack_gets_bonus_when_enemy_is_vulnerable(self) -> None:
        attack = Card("Golpe Rápido", "attack", amount=5, cost=1, base_value=4)
        player = PlayerState(hp=30, max_hp=30)
        normal_enemy = EnemyState(vulnerable_turns=0)
        vuln_enemy = EnemyState(vulnerable_turns=2)

        self.assertGreater(
            compute_turn_value(attack, player, vuln_enemy, enemy_intent_attack=6),
            compute_turn_value(attack, player, normal_enemy, enemy_intent_attack=6),
        )

    def test_deck_has_distinct_cards(self) -> None:
        deck = create_deck()
        self.assertGreaterEqual(len(deck), 8)
        self.assertEqual(len({c.name for c in deck}), len(deck))


if __name__ == "__main__":
    unittest.main()
