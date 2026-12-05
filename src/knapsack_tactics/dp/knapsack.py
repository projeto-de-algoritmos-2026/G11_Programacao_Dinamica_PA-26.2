"""Solver exato para o problema da Mochila 0/1 (Knapsack 0/1) com Programação Dinâmica."""

from knapsack_tactics.models.entities import KnapsackResult


def solve_knapsack_01_detailed(
    weights: list[int],
    values: list[int],
    capacity: int,
) -> KnapsackResult:
    """
    Resolve Knapsack 0/1 com DP bottom-up e reconstrói os índices escolhidos.

    Complexidade de tempo: O(n * capacity)
    Complexidade de espaço: O(n * capacity)

    Args:
        weights: Pesos (custos de energia) não negativos de cada item.
        values: Valores estratégicos de cada item.
        capacity: Orçamento máximo de energia disponível.

    Returns:
        KnapsackResult contendo valor máximo, índices escolhidos e tabela dp[i][w].
    """
    if len(weights) != len(values):
        raise ValueError("As listas weights e values devem ter o mesmo tamanho.")
    if capacity < 0:
        raise ValueError("A capacidade (energia) não pode ser negativa.")
    if any(w < 0 for w in weights):
        raise ValueError("Os pesos (custos) não podem ser negativos.")

    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        w = weights[i - 1]
        v = values[i - 1]
        for cap in range(capacity + 1):
            dp[i][cap] = dp[i - 1][cap]
            if w <= cap:
                candidate = dp[i - 1][cap - w] + v
                if candidate > dp[i][cap]:
                    dp[i][cap] = candidate

    # Reconstrução da solução ótima via backtracking na tabela dp
    chosen_indices: list[int] = []
    cap = capacity
    for i in range(n, 0, -1):
        if dp[i][cap] != dp[i - 1][cap]:
            idx = i - 1
            chosen_indices.append(idx)
            cap -= weights[idx]

    chosen_indices.reverse()
    return KnapsackResult(
        max_value=dp[n][capacity],
        chosen_indices=chosen_indices,
        dp_table=dp,
    )


def solve_knapsack_01(
    weights: list[int],
    values: list[int],
    capacity: int,
) -> tuple[int, list[int]]:
    """
    Interface simplificada do solver Knapsack 0/1.

    Retorna (valor_maximo, indices_escolhidos).
    """
    result = solve_knapsack_01_detailed(weights, values, capacity)
    return result.max_value, result.chosen_indices
