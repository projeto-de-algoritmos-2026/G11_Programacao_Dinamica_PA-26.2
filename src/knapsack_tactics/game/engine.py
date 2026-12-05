"""Motor de combate por turnos de Knapsack Tactics."""

from dataclasses import dataclass
import random

from knapsack_tactics.ai.enemy_ai import plan_enemy_turn
from knapsack_tactics.analytics.efficiency import EfficiencyTracker
from knapsack_tactics.dp.knapsack import solve_knapsack_01_detailed
from knapsack_tactics.game.cards import compute_turn_values, create_deck, draw_hand
from knapsack_tactics.models.entities import (
    Card,
    EnemyIntent,
    EnemyState,
    KnapsackResult,
    PlayerState,
    TurnRecord,
)


@dataclass
class TurnSetup:
    """Snapshot preparado no início de cada turno."""

    turn: int
    hand: list[Card]
    turn_values: list[int]
    enemy_intent: EnemyIntent
    optimal_result: KnapsackResult


class GameEngine:
    """Orquestra o estado do duelo por turnos e integra DP, IA e métricas."""

    def __init__(
        self,
        player: PlayerState | None = None,
        enemy: EnemyState | None = None,
        deck: list[Card] | None = None,
        hand_size: int = 5,
        seed: int | None = None,
    ) -> None:
        self.player = player if player is not None else PlayerState()
        self.enemy = enemy if enemy is not None else EnemyState()
        self.deck = deck if deck is not None else create_deck()
        self.hand_size = hand_size
        self.rng = random.Random(seed)
        self.tracker = EfficiencyTracker()
        self.turn = 1

    @property
    def is_over(self) -> bool:
        """Indica se a partida terminou."""
        return self.player.hp <= 0 or self.enemy.hp <= 0

    @property
    def player_won(self) -> bool:
        """Indica se o jogador venceu a partida."""
        return self.enemy.hp <= 0 and self.player.hp > 0

    def prepare_turn(self) -> TurnSetup:
        """Prepara intenção do inimigo, mão do jogador e solução ótima da DP."""
        self.player.shield = 0
        self.enemy.shield = 0

        enemy_intent = plan_enemy_turn(
            self.enemy,
            self.player,
            rng=self.rng,
        )
        hand = draw_hand(self.deck, hand_size=self.hand_size, rng=self.rng)
        turn_values = compute_turn_values(
            hand,
            self.player,
            self.enemy,
            enemy_intent.total_attack,
        )
        costs = [card.cost for card in hand]
        optimal_result = solve_knapsack_01_detailed(
            costs,
            turn_values,
            self.player.energy_budget,
        )

        return TurnSetup(
            turn=self.turn,
            hand=hand,
            turn_values=turn_values,
            enemy_intent=enemy_intent,
            optimal_result=optimal_result,
        )

    def apply_player_cards(self, selected: list[Card]) -> int:
        """Aplica os efeitos das cartas escolhidas pelo jogador e retorna dano causado."""
        total_damage = 0
        for card in selected:
            if card.kind == "attack":
                dmg = card.amount
                if self.enemy.vulnerable_turns > 0:
                    dmg = int(dmg * 1.5)
                blocked = min(self.enemy.shield, dmg)
                self.enemy.shield -= blocked
                effective = dmg - blocked
                self.enemy.hp = max(0, self.enemy.hp - effective)
                total_damage += effective
            elif card.kind == "shield":
                self.player.shield += card.amount
            elif card.kind == "heal":
                self.player.hp = min(self.player.max_hp, self.player.hp + card.amount)
            elif card.kind == "vulnerable":
                self.enemy.vulnerable_turns += card.amount
        return total_damage

    def execute_turn(self, setup: TurnSetup, chosen_indices: list[int]) -> tuple[TurnRecord, int]:
        """
        Valida e executa a jogada do jogador e a resposta do inimigo.

        Retorna (TurnRecord, dano_recebido_pelo_jogador).
        """
        if len(set(chosen_indices)) != len(chosen_indices):
            raise ValueError("Não é permitido repetir a mesma carta (Knapsack 0/1).")
        if any(i < 0 or i >= len(setup.hand) for i in chosen_indices):
            raise ValueError("Índice de carta inválido.")

        chosen_cards = [setup.hand[i] for i in chosen_indices]
        energy_used = sum(card.cost for card in chosen_cards)
        if energy_used > self.player.energy_budget:
            raise ValueError(
                f"Custo total ({energy_used}) excede a energia ({self.player.energy_budget})."
            )

        player_turn_value = sum(setup.turn_values[i] for i in chosen_indices)
        self.apply_player_cards(chosen_cards)

        damage_taken = 0
        if self.enemy.hp > 0:
            damage_taken = self._execute_enemy_intent(setup.enemy_intent)

        if self.enemy.vulnerable_turns > 0:
            self.enemy.vulnerable_turns -= 1

        record = self.tracker.record_turn(
            turn=setup.turn,
            player_value=player_turn_value,
            optimal_value=setup.optimal_result.max_value,
            energy_used=energy_used,
            energy_budget=self.player.energy_budget,
            chosen_card_names=[c.name for c in chosen_cards],
            optimal_card_names=[setup.hand[i].name for i in setup.optimal_result.chosen_indices],
        )
        self.turn += 1
        return record, damage_taken

    def _execute_enemy_intent(self, intent: EnemyIntent) -> int:
        """Executa as ações planejadas pelo inimigo e retorna dano sofrido pelo jogador."""
        if intent.total_shield > 0:
            self.enemy.shield += intent.total_shield
        if intent.total_heal > 0:
            self.enemy.hp = min(self.enemy.max_hp, self.enemy.hp + intent.total_heal)

        damage_taken = max(0, intent.total_attack - self.player.shield)
        self.player.hp = max(0, self.player.hp - damage_taken)
        return damage_taken
