"""Testes unitários para o motor de combate por turnos."""

import unittest

from knapsack_tactics.game.engine import GameEngine
from knapsack_tactics.models.entities import EnemyState, PlayerState


class TestGameEngine(unittest.TestCase):
    def test_execute_optimal_turn_records_100_percent_efficiency(self) -> None:
        engine = GameEngine(
            player=PlayerState(hp=30, max_hp=30, energy_budget=6),
            enemy=EnemyState(hp=45, max_hp=45, energy_budget=4),
            seed=7,
        )
        setup = engine.prepare_turn()
        record, _ = engine.execute_turn(setup, setup.optimal_result.chosen_indices)

        self.assertAlmostEqual(record.efficiency, 100.0)
        self.assertEqual(engine.turn, 2)

    def test_rejects_duplicate_card_indices_and_overbudget(self) -> None:
        engine = GameEngine(
            player=PlayerState(hp=30, max_hp=30, energy_budget=1),
            seed=7,
        )
        setup = engine.prepare_turn()

        with self.assertRaises(ValueError):
            engine.execute_turn(setup, [0, 0])

        expensive = [i for i, card in enumerate(setup.hand) if card.cost > 1]
        if expensive:
            with self.assertRaises(ValueError):
                engine.execute_turn(setup, [expensive[0]])


if __name__ == "__main__":
    unittest.main()
