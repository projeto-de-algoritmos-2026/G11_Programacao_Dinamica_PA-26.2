"""Interface gráfica simples em Pygame para Knapsack Tactics."""

from __future__ import annotations

import pygame

from knapsack_tactics.game.engine import GameEngine, TurnSetup
from knapsack_tactics.models.entities import Card

WIDTH, HEIGHT = 1040, 700
FPS = 60

BG_COLOR = (20, 24, 36)
PANEL_COLOR = (30, 37, 54)
PANEL_BORDER = (55, 67, 94)
CARD_BG = (38, 47, 68)
CARD_HOVER = (48, 60, 86)
CARD_SELECTED = (59, 130, 246)
CARD_HINT = (245, 158, 11)

TEXT_PRIMARY = (241, 245, 249)
TEXT_MUTED = (148, 163, 184)
GREEN = (34, 197, 94)
RED = (239, 68, 68)
BLUE = (59, 130, 246)
PURPLE = (168, 85, 247)
AMBER = (245, 158, 11)

KIND_COLORS = {
    "attack": RED,
    "shield": BLUE,
    "heal": GREEN,
    "vulnerable": PURPLE,
}

KIND_LABELS = {
    "attack": "ATAQUE",
    "shield": "ESCUDO",
    "heal": "CURA",
    "vulnerable": "VULNERÁVEL",
}


class KnapsackGUI:
    """Controlador da interface gráfica Pygame reutilizando o GameEngine."""

    def __init__(self, seed: int | None = None) -> None:
        pygame.init()
        pygame.display.set_caption("Knapsack Tactics — Programação Dinâmica (0/1)")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()

        self.font_title = pygame.font.SysFont("segoeui", 26, bold=True)
        self.font_lg = pygame.font.SysFont("segoeui", 20, bold=True)
        self.font_md = pygame.font.SysFont("segoeui", 16)
        self.font_sm = pygame.font.SysFont("segoeui", 13)
        self.font_bold_sm = pygame.font.SysFont("segoeui", 13, bold=True)

        self.seed = seed
        self.engine = GameEngine(seed=seed)
        self.setup: TurnSetup = self.engine.prepare_turn()
        self.selected_indices: set[int] = set()
        self.show_hint = False
        self.status_message = (
            "Clique nas cartas para selecioná-las respeitando a energia (Knapsack 0/1)."
        )

        self.card_rects: list[pygame.Rect] = []
        self.btn_play = pygame.Rect(WIDTH - 230, HEIGHT - 72, 200, 46)
        self.btn_hint = pygame.Rect(WIDTH - 310, 18, 130, 38)
        self.btn_restart = pygame.Rect(WIDTH - 165, 18, 135, 38)

    def reset_game(self) -> None:
        """Reinicia uma nova partida."""
        self.engine = GameEngine(seed=self.seed)
        self.setup = self.engine.prepare_turn()
        self.selected_indices.clear()
        self.show_hint = False
        self.status_message = "Nova partida iniciada! Escolha suas cartas."

    def selected_energy(self) -> int:
        """Retorna a soma dos custos das cartas selecionadas no turno."""
        return sum(self.setup.hand[i].cost for i in self.selected_indices)

    def selected_value(self) -> int:
        """Retorna a soma dos valores contextuais das cartas selecionadas."""
        return sum(self.setup.turn_values[i] for i in self.selected_indices)

    def toggle_card(self, idx: int) -> None:
        """Seleciona ou desmarca uma carta validando o orçamento de energia."""
        if idx in self.selected_indices:
            self.selected_indices.remove(idx)
            return

        card = self.setup.hand[idx]
        new_cost = self.selected_energy() + card.cost
        if new_cost > self.engine.player.energy_budget:
            self.status_message = (
                f"Energia insuficiente para '{card.name}' "
                f"({new_cost}/{self.engine.player.energy_budget})."
            )
            return

        self.selected_indices.add(idx)

    def confirm_turn(self) -> None:
        """Executa o turno atual e prepara o próximo (se o jogo não acabou)."""
        chosen = sorted(self.selected_indices)
        record, damage_taken = self.engine.execute_turn(self.setup, chosen)

        self.status_message = (
            f"Turno {record.turn}: Valor {record.player_value}/{record.optimal_value} "
            f"({record.efficiency:.1f}%) | Dano recebido: {damage_taken}"
        )
        self.selected_indices.clear()
        self.show_hint = False

        if not self.engine.is_over:
            self.setup = self.engine.prepare_turn()

    def _draw_hp_bar(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        hp: int,
        max_hp: int,
        color: tuple[int, int, int],
    ) -> None:
        pygame.draw.rect(self.screen, (15, 20, 30), (x, y, w, h), border_radius=8)
        ratio = max(0.0, min(1.0, hp / max_hp if max_hp > 0 else 0.0))
        fill_w = int(w * ratio)
        if fill_w > 0:
            pygame.draw.rect(self.screen, color, (x, y, fill_w, h), border_radius=8)
        pygame.draw.rect(self.screen, PANEL_BORDER, (x, y, w, h), width=1, border_radius=8)
        label = self.font_bold_sm.render(f"HP: {hp} / {max_hp}", True, TEXT_PRIMARY)
        self.screen.blit(label, label.get_rect(center=(x + w // 2, y + h // 2)))

    def _draw_button(
        self,
        rect: pygame.Rect,
        text: str,
        bg: tuple[int, int, int],
        active_border: tuple[int, int, int] | None = None,
    ) -> None:
        hovered = rect.collidepoint(pygame.mouse.get_pos())
        fill = tuple(min(255, c + 18) for c in bg) if hovered else bg
        pygame.draw.rect(self.screen, fill, rect, border_radius=10)
        if active_border:
            pygame.draw.rect(self.screen, active_border, rect, width=2, border_radius=10)
        label = self.font_md.render(text, True, TEXT_PRIMARY)
        self.screen.blit(label, label.get_rect(center=rect.center))

    def _draw_top_bar(self) -> None:
        pygame.draw.rect(self.screen, PANEL_COLOR, (0, 0, WIDTH, 74))
        pygame.draw.line(self.screen, PANEL_BORDER, (0, 74), (WIDTH, 74), 2)

        title = self.font_title.render("KNAPSACK TACTICS", True, TEXT_PRIMARY)
        self.screen.blit(title, (28, 14))
        subtitle = self.font_sm.render(
            f"Turno {self.setup.turn}  |  Mochila 0/1: maximize o valor dentro da energia",
            True,
            TEXT_MUTED,
        )
        self.screen.blit(subtitle, (30, 46))

        hint_bg = (146, 94, 10) if self.show_hint else (55, 65, 81)
        self._draw_button(
            self.btn_hint,
            "Ocultar Dica" if self.show_hint else "Dica DP",
            hint_bg,
            AMBER if self.show_hint else None,
        )
        self._draw_button(self.btn_restart, "Reiniciar", (55, 65, 81))

    def _draw_combatants(self) -> None:
        player_rect = pygame.Rect(30, 96, 460, 175)
        enemy_rect = pygame.Rect(550, 96, 460, 175)

        # Painel do Jogador
        pygame.draw.rect(self.screen, PANEL_COLOR, player_rect, border_radius=12)
        pygame.draw.rect(self.screen, PANEL_BORDER, player_rect, width=1, border_radius=12)
        self.screen.blit(self.font_lg.render("Jogador", True, TEXT_PRIMARY), (50, 112))
        self._draw_hp_bar(
            50, 150, 420, 26, self.engine.player.hp, self.engine.player.max_hp, GREEN
        )

        used = self.selected_energy()
        budget = self.engine.player.energy_budget
        rem = budget - used
        energy_txt = self.font_md.render(
            f"Energia disponível: {rem}/{budget}  |  Valor selecionado: {self.selected_value()}",
            True,
            TEXT_PRIMARY,
        )
        self.screen.blit(energy_txt, (50, 195))

        if self.show_hint:
            opt_val = self.setup.optimal_result.max_value
            hint_txt = self.font_sm.render(
                f"Dica DP: valor ótimo neste turno = {opt_val} (cartas destacadas em dourado)",
                True,
                AMBER,
            )
            self.screen.blit(hint_txt, (50, 228))

        # Painel do Inimigo
        pygame.draw.rect(self.screen, PANEL_COLOR, enemy_rect, border_radius=12)
        pygame.draw.rect(self.screen, PANEL_BORDER, enemy_rect, width=1, border_radius=12)

        enemy_title = self.engine.enemy.name
        if self.engine.enemy.vulnerable_turns > 0:
            enemy_title += f"  [Vulnerável {self.engine.enemy.vulnerable_turns}t]"
        self.screen.blit(self.font_lg.render(enemy_title, True, TEXT_PRIMARY), (570, 112))
        self._draw_hp_bar(
            570, 150, 420, 26, self.engine.enemy.hp, self.engine.enemy.max_hp, RED
        )

        intent_label = self.font_bold_sm.render("INTENÇÃO DO TURNO (IA 0/1):", True, AMBER)
        self.screen.blit(intent_label, (570, 192))
        intent_desc = self.font_md.render(self.setup.enemy_intent.describe(), True, TEXT_PRIMARY)
        self.screen.blit(intent_desc, (570, 216))

    def _draw_status_banner(self) -> None:
        banner = pygame.Rect(30, 290, WIDTH - 60, 42)
        pygame.draw.rect(self.screen, (25, 32, 48), banner, border_radius=8)
        pygame.draw.rect(self.screen, PANEL_BORDER, banner, width=1, border_radius=8)
        msg = self.font_md.render(self.status_message, True, TEXT_PRIMARY)
        self.screen.blit(msg, msg.get_rect(midleft=(48, banner.centery)))

    def _draw_card(self, card: Card, turn_val: int, idx: int, rect: pygame.Rect) -> None:
        is_selected = idx in self.selected_indices
        is_optimal = self.show_hint and idx in self.setup.optimal_result.chosen_indices
        hovered = rect.collidepoint(pygame.mouse.get_pos())

        bg = CARD_HOVER if hovered else CARD_BG
        pygame.draw.rect(self.screen, bg, rect, border_radius=12)

        border_color = PANEL_BORDER
        border_w = 1
        if is_selected:
            border_color = CARD_SELECTED
            border_w = 3
        elif is_optimal:
            border_color = CARD_HINT
            border_w = 3
        pygame.draw.rect(self.screen, border_color, rect, width=border_w, border_radius=12)

        kind_color = KIND_COLORS.get(card.kind, BLUE)
        kind_label = KIND_LABELS.get(card.kind, card.kind.upper())

        # Tag de tipo
        tag_rect = pygame.Rect(rect.x + 12, rect.y + 12, 102, 22)
        pygame.draw.rect(self.screen, kind_color, tag_rect, border_radius=6)
        self.screen.blit(
            self.font_bold_sm.render(kind_label, True, TEXT_PRIMARY),
            self.font_bold_sm.render(kind_label, True, TEXT_PRIMARY).get_rect(
                center=tag_rect.center
            ),
        )

        # Custo de energia (peso w_i)
        cost_center = (rect.right - 24, rect.y + 24)
        pygame.draw.circle(self.screen, BLUE, cost_center, 15)
        cost_lbl = self.font_bold_sm.render(str(card.cost), True, TEXT_PRIMARY)
        self.screen.blit(cost_lbl, cost_lbl.get_rect(center=cost_center))

        # Nome da carta
        name_surf = self.font_md.render(card.name, True, TEXT_PRIMARY)
        self.screen.blit(name_surf, (rect.x + 14, rect.y + 52))

        # Efeito
        effect_map = {
            "attack": f"Dano: {card.amount}",
            "shield": f"Escudo: +{card.amount}",
            "heal": f"Cura: +{card.amount}",
            "vulnerable": f"Vulnerável: {card.amount}t",
        }
        eff_surf = self.font_md.render(
            effect_map.get(card.kind, str(card.amount)), True, TEXT_MUTED
        )
        self.screen.blit(eff_surf, (rect.x + 14, rect.y + 90))

        # Valor estratégico (v_i)
        val_surf = self.font_lg.render(f"Valor: {turn_val}", True, AMBER)
        self.screen.blit(val_surf, (rect.x + 14, rect.y + 145))

        # Indicadores inferiores
        if is_selected:
            sel_surf = self.font_bold_sm.render("SELECIONADA", True, BLUE)
            self.screen.blit(sel_surf, (rect.x + 14, rect.bottom - 28))
        elif is_optimal:
            opt_surf = self.font_bold_sm.render("ÓTIMA (DP)", True, AMBER)
            self.screen.blit(opt_surf, (rect.x + 14, rect.bottom - 28))

    def _draw_hand(self) -> None:
        self.card_rects.clear()
        n = len(self.setup.hand)
        card_w = 180
        card_h = 225
        gap = 18
        total_w = n * card_w + max(0, n - 1) * gap
        start_x = (WIDTH - total_w) // 2
        y = 355

        for idx, (card, turn_val) in enumerate(zip(self.setup.hand, self.setup.turn_values)):
            rect = pygame.Rect(start_x + idx * (card_w + gap), y, card_w, card_h)
            self.card_rects.append(rect)
            self._draw_card(card, turn_val, idx, rect)

        btn_label = (
            f"Jogar Cartas ({len(self.selected_indices)})"
            if self.selected_indices
            else "Passar Turno"
        )
        self._draw_button(self.btn_play, btn_label, GREEN if self.selected_indices else BLUE)

    def _draw_game_over(self) -> None:
        panel = pygame.Rect(80, 110, WIDTH - 160, HEIGHT - 170)
        pygame.draw.rect(self.screen, PANEL_COLOR, panel, border_radius=14)
        pygame.draw.rect(self.screen, PANEL_BORDER, panel, width=2, border_radius=14)

        won = self.engine.player_won
        headline = "VITÓRIA!" if won else "DERROTA"
        head_color = GREEN if won else RED
        self.screen.blit(self.font_title.render(headline, True, head_color), (120, 140))

        eff = self.engine.tracker.overall_efficiency()
        summary = self.font_lg.render(
            f"Eficiência acumulada vs. DP ótima: {eff:.1f}% "
            f"({self.engine.tracker.total_player_value}/"
            f"{self.engine.tracker.total_optimal_value})",
            True,
            AMBER,
        )
        self.screen.blit(summary, (120, 185))

        y = 235
        for rec in self.engine.tracker.records[-8:]:
            line = (
                f"Turno {rec.turn}: {rec.player_value}/{rec.optimal_value} "
                f"({rec.efficiency:.1f}%) | Energia {rec.energy_used}/{rec.energy_budget}"
            )
            self.screen.blit(self.font_md.render(line, True, TEXT_PRIMARY), (120, y))
            y += 32

        replay_rect = pygame.Rect(WIDTH // 2 - 110, HEIGHT - 135, 220, 48)
        self._draw_button(replay_rect, "Jogar Novamente", BLUE)
        self.btn_play = replay_rect

    def run(self) -> None:
        """Loop principal da janela Pygame."""
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    pos = event.pos
                    if self.btn_restart.collidepoint(pos):
                        self.reset_game()
                    elif self.engine.is_over:
                        if self.btn_play.collidepoint(pos):
                            self.reset_game()
                    else:
                        if self.btn_hint.collidepoint(pos):
                            self.show_hint = not self.show_hint
                        elif self.btn_play.collidepoint(pos):
                            self.confirm_turn()
                        else:
                            for idx, rect in enumerate(self.card_rects):
                                if rect.collidepoint(pos):
                                    self.toggle_card(idx)
                                    break

            self.screen.fill(BG_COLOR)
            self._draw_top_bar()
            if self.engine.is_over:
                self._draw_game_over()
            else:
                self._draw_combatants()
                self._draw_status_banner()
                self._draw_hand()

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()


def play_gui(seed: int | None = None) -> None:
    """Inicia a interface gráfica Pygame de Knapsack Tactics."""
    KnapsackGUI(seed=seed).run()
