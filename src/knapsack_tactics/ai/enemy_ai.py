"""IA do inimigo utilizando Knapsack 0/1 para planejar ações dentro de seu orçamento."""

import random

from knapsack_tactics.dp.knapsack import solve_knapsack_01
from knapsack_tactics.models.entities import (
    EnemyAction,
    EnemyIntent,
    EnemyState,
    PlayerState,
)


def create_enemy_action_pool() -> list[EnemyAction]:
    """Cria o conjunto de ações possíveis do inimigo."""
    return [
        EnemyAction("Investida Leve", "attack", amount=4, cost=1, base_value=4),
        EnemyAction("Golpe Esmagador", "attack", amount=8, cost=3, base_value=8),
        EnemyAction("Corte Preciso", "attack", amount=6, cost=2, base_value=6),
        EnemyAction("Carapaça de Ferro", "shield", amount=5, cost=2, base_value=4),
        EnemyAction("Postura Firme", "shield", amount=3, cost=1, base_value=3),
        EnemyAction("Fôlego Sombrio", "heal", amount=5, cost=2, base_value=4),
    ]


def compute_enemy_action_value(
    action: EnemyAction,
    enemy: EnemyState,
    player: PlayerState,
) -> int:
    """Recalcula o valor estratégico da ação do inimigo conforme o estado da luta."""
    value = action.base_value

    if action.kind == "heal":
        if enemy.hp <= enemy.max_hp * 0.5:
            value += 4
        elif enemy.hp == enemy.max_hp:
            value = max(1, value - 3)
    elif action.kind == "shield" and enemy.hp <= enemy.max_hp * 0.4:
        value += 2
    elif action.kind == "attack" and player.hp <= player.max_hp * 0.4:
        value += 3

    return value


def plan_enemy_turn(
    enemy: EnemyState,
    player: PlayerState,
    action_pool: list[EnemyAction] | None = None,
    hand_size: int = 4,
    rng: random.Random | None = None,
) -> EnemyIntent:
    """
    Seleciona a intenção do inimigo no início do turno via Knapsack 0/1.

    O inimigo recebe uma mão de ações distintas e resolve o problema 0/1 com
    sua própria capacidade de energia (enemy.energy_budget).
    """
    pool = action_pool if action_pool is not None else create_enemy_action_pool()
    sampler = rng if rng is not None else random

    drawn = sampler.sample(pool, k=min(hand_size, len(pool)))
    weights = [action.cost for action in drawn]
    values = [compute_enemy_action_value(action, enemy, player) for action in drawn]

    optimal_value, chosen_indices = solve_knapsack_01(weights, values, enemy.energy_budget)
    chosen_actions = [drawn[i] for i in chosen_indices]

    return EnemyIntent(
        actions=chosen_actions,
        total_attack=sum(a.amount for a in chosen_actions if a.kind == "attack"),
        total_shield=sum(a.amount for a in chosen_actions if a.kind == "shield"),
        total_heal=sum(a.amount for a in chosen_actions if a.kind == "heal"),
        total_cost=sum(a.cost for a in chosen_actions),
        optimal_value=optimal_value,
    )
