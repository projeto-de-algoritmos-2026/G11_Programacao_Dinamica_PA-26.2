"""Catálogo de cartas, compra de mão e cálculo contextual de valores."""

import random

from knapsack_tactics.models.entities import Card, EnemyState, PlayerState


def create_deck() -> list[Card]:
    """Cria o baralho base de cartas do jogador."""
    return [
        Card("Golpe Rápido", "attack", amount=5, cost=1, base_value=4),
        Card("Corte Duplo", "attack", amount=9, cost=2, base_value=7),
        Card("Impacto Brutal", "attack", amount=14, cost=4, base_value=11),
        Card("Estocada Precisa", "attack", amount=7, cost=1, base_value=6),
        Card("Postura Defensiva", "shield", amount=7, cost=2, base_value=5),
        Card("Bastião", "shield", amount=12, cost=3, base_value=8),
        Card("Poção Menor", "heal", amount=6, cost=2, base_value=4),
        Card("Fôlego Renovado", "heal", amount=10, cost=3, base_value=7),
        Card("Fenda Tática", "vulnerable", amount=2, cost=1, base_value=4),
    ]


def draw_hand(
    deck: list[Card],
    hand_size: int = 5,
    rng: random.Random | None = None,
) -> list[Card]:
    """Compra uma mão de cartas distintas (restrição 0/1) do baralho."""
    sampler = rng if rng is not None else random
    return sampler.sample(deck, k=min(hand_size, len(deck)))


def compute_turn_value(
    card: Card,
    player: PlayerState,
    enemy: EnemyState,
    enemy_intent_attack: int,
) -> int:
    """
    Ajusta o valor estratégico (v_i) da carta conforme o contexto do turno.

    O cálculo ocorre antes de rodar a DP, mantendo o problema do turno como
    um Knapsack 0/1 clássico com pesos e valores inteiros fixos.
    """
    val = card.base_value

    if card.kind == "shield" and enemy_intent_attack >= 8:
        val += 3
    elif card.kind == "heal" and player.hp <= player.max_hp * 0.5:
        val += 4
    elif card.kind == "attack":
        if enemy_intent_attack <= 4:
            val += 2
        if enemy.vulnerable_turns > 0:
            val += 3
    elif card.kind == "vulnerable" and enemy.vulnerable_turns == 0:
        val += 2

    return val


def compute_turn_values(
    hand: list[Card],
    player: PlayerState,
    enemy: EnemyState,
    enemy_intent_attack: int,
) -> list[int]:
    """Calcula o vetor de valores contextuais para todas as cartas da mão."""
    return [compute_turn_value(card, player, enemy, enemy_intent_attack) for card in hand]
