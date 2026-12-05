"""Testes unitários para o rastreador e relatório de eficiência."""

import unittest

from knapsack_tactics.analytics.efficiency import EfficiencyTracker


class TestEfficiencyTracker(unittest.TestCase):
    def test_overall_and_average_efficiency(self) -> None:
        tracker = EfficiencyTracker()
        tracker.record_turn(
            turn=1,
            player_value=10,
            optimal_value=10,
            energy_used=5,
            energy_budget=6,
            chosen_card_names=["Golpe Rápido"],
            optimal_card_names=["Golpe Rápido"],
        )
        tracker.record_turn(
            turn=2,
            player_value=5,
            optimal_value=10,
            energy_used=3,
            energy_budget=6,
            chosen_card_names=["Postura Defensiva"],
            optimal_card_names=["Bastião"],
        )

        self.assertAlmostEqual(tracker.overall_efficiency(), 75.0)
        self.assertAlmostEqual(tracker.average_turn_efficiency(), 75.0)
        report = tracker.format_report()
        self.assertIn("75.0%", report)
        self.assertIn("Turno 1", report)
        self.assertIn("Turno 2", report)


if __name__ == "__main__":
    unittest.main()
