"""Rastreamento e relatório de eficiência do jogador em relação ao ótimo da DP."""

from knapsack_tactics.models.entities import TurnRecord


class EfficiencyTracker:
    """Armazena os turnos da partida e calcula a eficiência comparada à DP."""

    def __init__(self) -> None:
        self.records: list[TurnRecord] = []

    def record_turn(
        self,
        turn: int,
        player_value: int,
        optimal_value: int,
        energy_used: int,
        energy_budget: int,
        chosen_card_names: list[str],
        optimal_card_names: list[str],
    ) -> TurnRecord:
        """Registra o resultado de um turno e retorna o TurnRecord criado."""
        record = TurnRecord(
            turn=turn,
            player_value=player_value,
            optimal_value=optimal_value,
            energy_used=energy_used,
            energy_budget=energy_budget,
            chosen_card_names=list(chosen_card_names),
            optimal_card_names=list(optimal_card_names),
        )
        self.records.append(record)
        return record

    @property
    def total_player_value(self) -> int:
        """Soma dos valores obtidos pelo jogador na partida."""
        return sum(r.player_value for r in self.records)

    @property
    def total_optimal_value(self) -> int:
        """Soma dos valores ótimos da DP na partida."""
        return sum(r.optimal_value for r in self.records)

    def overall_efficiency(self) -> float:
        """Eficiência acumulada (%) na partida."""
        if self.total_optimal_value <= 0:
            return 100.0
        return (self.total_player_value / self.total_optimal_value) * 100.0

    def average_turn_efficiency(self) -> float:
        """Média aritmética da eficiência (%) por turno."""
        if not self.records:
            return 100.0
        return sum(r.efficiency for r in self.records) / len(self.records)

    def format_report(self) -> str:
        """Formata um relatório completo de eficiência turno a turno."""
        if not self.records:
            return "Nenhum turno registrado."

        lines = [
            f"Eficiência acumulada vs. DP ótima: {self.overall_efficiency():.1f}% "
            f"({self.total_player_value}/{self.total_optimal_value})",
            f"Eficiência média por turno: {self.average_turn_efficiency():.1f}%",
            "Resumo por turno:",
        ]
        for r in self.records:
            chosen_str = ", ".join(r.chosen_card_names) if r.chosen_card_names else "Nenhuma"
            optimal_str = ", ".join(r.optimal_card_names) if r.optimal_card_names else "Nenhuma"
            lines.append(
                f"  Turno {r.turn}: {r.player_value}/{r.optimal_value} ({r.efficiency:.1f}%) "
                f"| Energia {r.energy_used}/{r.energy_budget} "
                f"| Sua jogada: [{chosen_str}] | Ótimo DP: [{optimal_str}]"
            )
        return "\n".join(lines)
