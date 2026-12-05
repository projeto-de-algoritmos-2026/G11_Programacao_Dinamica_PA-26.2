"""Testes unitários para o solver Knapsack 0/1."""

import unittest

from knapsack_tactics.dp.knapsack import solve_knapsack_01, solve_knapsack_01_detailed


class TestKnapsack01(unittest.TestCase):
    def test_classic_instance(self) -> None:
        weights = [1, 2, 4, 2, 3]
        values = [4, 7, 11, 5, 8]
        max_val, indices = solve_knapsack_01(weights, values, capacity=6)

        self.assertEqual(max_val, 19)  # itens 0 (w=1,v=4), 1 (w=2,v=7), 4 (w=3,v=8)
        self.assertEqual(sum(weights[i] for i in indices), 6)
        self.assertEqual(sum(values[i] for i in indices), 19)

    def test_zero_capacity_returns_empty(self) -> None:
        max_val, indices = solve_knapsack_01([1, 2, 3], [5, 10, 15], capacity=0)
        self.assertEqual(max_val, 0)
        self.assertEqual(indices, [])

    def test_empty_items_returns_zero(self) -> None:
        result = solve_knapsack_01_detailed([], [], capacity=6)
        self.assertEqual(result.max_value, 0)
        self.assertEqual(result.chosen_indices, [])
        self.assertEqual(len(result.dp_table), 1)

    def test_items_heavier_than_capacity_are_ignored(self) -> None:
        max_val, indices = solve_knapsack_01([7, 8], [10, 20], capacity=6)
        self.assertEqual(max_val, 0)
        self.assertEqual(indices, [])

    def test_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            solve_knapsack_01([1, 2], [3], capacity=5)
        with self.assertRaises(ValueError):
            solve_knapsack_01([1], [3], capacity=-1)
        with self.assertRaises(ValueError):
            solve_knapsack_01([-1], [3], capacity=5)


if __name__ == "__main__":
    unittest.main()
