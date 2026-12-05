"""Modelos de dados compartilhados entre as frentes de DP/IA e Jogo/UI."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Card:
    """Representa uma carta na mão do jogador."""

    name: str
    kind: str  # "attack", "shield", "heal", "vulnerable"
    amount: int
    cost: int
    base_value: int


@dataclass(frozen=True)
class EnemyAction:
    """Representa uma ação disponível na mão do inimigo."""

    name: str
    kind: str  # "attack", "shield", "heal"
    amount: int
    cost: int
    base_value: int


@dataclass
class EnemyIntent:
    """Intenção calculada pela IA do inimigo para o turno atual."""

    actions: list[EnemyAction] = field(default_factory=list)
    total_attack: int = 0
    total_shield: int = 0
    total_heal: int = 0
    total_cost: int = 0
    optimal_value: int = 0

    def describe(self) -> str:
        """Retorna uma descrição legível da intenção do inimigo."""
        parts: list[str] = []
        if self.total_attack > 0:
            parts.append(f"Atacar {self.total_attack}")
        if self.total_shield > 0:
            parts.append(f"Defender +{self.total_shield}")
        if self.total_heal > 0:
            parts.append(f"Curar +{self.total_heal}")
        if not parts:
            return "Aguardar (sem energia suficiente)"
        names = ", ".join(action.name for action in self.actions)
        return f"{' | '.join(parts)} ({names})"


@dataclass
class PlayerState:
    """Estado atual do jogador durante a partida."""

    hp: int = 30
    max_hp: int = 30
    energy_budget: int = 6
    shield: int = 0


@dataclass
class EnemyState:
    """Estado atual do inimigo durante a partida."""

    name: str = "Guardião da Mochila"
    hp: int = 45
    max_hp: int = 45
    energy_budget: int = 4
    shield: int = 0
    vulnerable_turns: int = 0


@dataclass
class KnapsackResult:
    """Resultado completo do solver de Knapsack 0/1."""

    max_value: int
    chosen_indices: list[int]
    dp_table: list[list[int]]


@dataclass(frozen=True)
class TurnRecord:
    """Registro de desempenho do jogador comparado ao ótimo da DP em um turno."""

    turn: int
    player_value: int
    optimal_value: int
    energy_used: int
    energy_budget: int
    chosen_card_names: list[str]
    optimal_card_names: list[str]

    @property
    def efficiency(self) -> float:
        """Percentual do valor ótimo alcançado neste turno (0.0 a 100.0)."""
        if self.optimal_value <= 0:
            return 100.0
        return (self.player_value / self.optimal_value) * 100.0
