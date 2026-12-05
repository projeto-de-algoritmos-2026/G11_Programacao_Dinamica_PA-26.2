"""Ponto de entrada para execução via `python -m knapsack_tactics`."""

import sys

from knapsack_tactics.ui.cli import play_game as play_cli


def main() -> None:
    """Inicia a interface gráfica Pygame (padrão) ou a CLI com `--cli`."""
    if "--cli" in sys.argv:
        play_cli()
        return

    try:
        from knapsack_tactics.ui.gui import play_gui
    except ImportError:
        print("Pygame não encontrado; iniciando modo CLI.\n")
        play_cli()
        return

    play_gui()


if __name__ == "__main__":
    main()
