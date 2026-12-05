"""Interface CLI interativa com suporte a Dica da DP e Relatório de Eficiência."""

from knapsack_tactics.game.engine import GameEngine, TurnSetup


def _format_dp_table(setup: TurnSetup) -> str:
    """Formata a tabela dp[i][w] para inspeção didática."""
    table = setup.optimal_result.dp_table
    max_cap = len(table[0]) - 1
    header = "i\\w | " + " ".join(f"{w:>3}" for w in range(max_cap + 1))
    sep = "-" * len(header)
    rows = [header, sep]
    for i, row in enumerate(table):
        label = " 0 " if i == 0 else f"#{i:<2}"
        rows.append(f"{label} | " + " ".join(f"{val:>3}" for val in row))
    return "\n".join(rows)


def _prompt_player_selection(setup: TurnSetup, energy_budget: int) -> list[int] | None:
    """Lê e valida a escolha do jogador ou comandos especiais (dica, tabela, sair)."""
    costs = [card.cost for card in setup.hand]

    while True:
        raw = input("Suas cartas (ex: 1 3, 'dica', 'tabela', ENTER passa, 'sair'): ").strip().lower()
        if raw == "sair":
            return None
        if raw == "":
            return []
        if raw in {"dica", "d"}:
            opt_indices = setup.optimal_result.chosen_indices
            opt_names = [f"[{i + 1}] {setup.hand[i].name}" for i in opt_indices]
            opt_cost = sum(costs[i] for i in opt_indices)
            print(
                f"  -> Dica da DP: {', '.join(opt_names) if opt_names else 'Nenhuma'} "
                f"(Valor ótimo: {setup.optimal_result.max_value}, Energia: {opt_cost}/{energy_budget})"
            )
            continue
        if raw in {"tabela", "t"}:
            print(_format_dp_table(setup))
            continue

        try:
            chosen_idx = [int(x) - 1 for x in raw.split()]
            if len(set(chosen_idx)) != len(chosen_idx):
                print("Não repita a mesma carta (regra Knapsack 0/1).")
                continue
            if any(i < 0 or i >= len(setup.hand) for i in chosen_idx):
                print("ID de carta inválido.")
                continue
            total_cost = sum(costs[i] for i in chosen_idx)
            if total_cost > energy_budget:
                print(f"Custo total ({total_cost}) excede a energia ({energy_budget}).")
                continue
            return chosen_idx
        except ValueError:
            print("Entrada inválida. Digite IDs separados por espaço ou 'dica'.")


def play_game(seed: int | None = None) -> None:
    """Executa uma partida completa de Knapsack Tactics no terminal."""
    engine = GameEngine(seed=seed)

    print("=== KNAPSACK TACTICS (CLI) ===")
    print("Escolha os IDs das cartas separados por espaço (ex.: 1 3), 'dica', 'tabela' ou ENTER para passar.\n")

    while not engine.is_over:
        setup = engine.prepare_turn()
        vuln_info = (
            f" | Vulnerável ({engine.enemy.vulnerable_turns}t)"
            if engine.enemy.vulnerable_turns > 0
            else ""
        )

        print(f"--- Turno {setup.turn} ---")
        print(
            f"Jogador HP: {engine.player.hp}/{engine.player.max_hp} "
            f"| Energia: {engine.player.energy_budget}"
        )
        print(
            f"Inimigo ({engine.enemy.name}) HP: {engine.enemy.hp}/{engine.enemy.max_hp}"
            f"{vuln_info} | Intenção: {setup.enemy_intent.describe()}"
        )
        print("Mão:")
        for idx, (card, val) in enumerate(zip(setup.hand, setup.turn_values), start=1):
            print(
                f"  [{idx}] {card.name:<18} | {card.kind:<10} ({card.amount:>2}) "
                f"| Custo: {card.cost} | Valor no turno: {val}"
            )

        chosen_idx = _prompt_player_selection(setup, engine.player.energy_budget)
        if chosen_idx is None:
            print("\nPartida encerrada pelo jogador.")
            break

        record, damage_taken = engine.execute_turn(setup, chosen_idx)
        if engine.enemy.hp > 0:
            print(
                f"Inimigo executou intenção (Ataque {setup.enemy_intent.total_attack}, "
                f"Escudo ativo {engine.player.shield} -> Dano recebido: {damage_taken})."
            )
        print(
            f"Valor da sua jogada: {record.player_value} | Ótimo da DP: {record.optimal_value} "
            f"({record.efficiency:.1f}%)\n"
        )

    print("=== FIM DE PARTIDA ===")
    if engine.is_over:
        print("Resultado:", "Vitória!" if engine.player_won else "Derrota.")
    print(engine.tracker.format_report())
