import random
from collections import Counter
from enum import Enum
from pathlib import Path
import pygame

# Initialize pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 1520
SCREEN_HEIGHT = 750
MAX_DISCARDS = 3

# Colors
GREEN = (12, 35, 32)
WHITE = (244, 246, 243)
BLACK = (12, 19, 20)
GRAY = (69, 83, 82)
LIGHT_GRAY = (167, 182, 177)
YELLOW = (240, 193, 91)
RED = (224, 103, 105)
BLUE = (48, 145, 125)
SURFACE = (20, 43, 40)
SURFACE_LIGHT = (29, 57, 52)
OUTLINE = (53, 82, 74)
MINT = (117, 205, 169)

# Setup display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Five Card Draw — Poker Room")
clock = pygame.time.Clock()
font_large = pygame.font.SysFont("segoeui", 36, bold=True)
font_medium = pygame.font.SysFont("segoeui", 25, bold=True)
font_small = pygame.font.SysFont("segoeui", 17)
font_tiny = pygame.font.SysFont("segoeui", 14)

CARD_WIDTH = 88
CARD_HEIGHT = 132
CARD_GAP = 14
PLAYER_CARD_X = 80
PLAYER_CARD_Y = 392
CPU_CARD_X = 80
CPU_CARD_Y = 166


class Difficulty(Enum):
    EASY = 1
    HARD = 2


class Card:
    def __init__(self, filename):
        asset_path = Path("assets") / filename
        self.filename = filename
        if asset_path.exists():
            raw_image = pygame.image.load(str(asset_path)).convert_alpha()
        else:
            raw_image = pygame.Surface((CARD_WIDTH, CARD_HEIGHT), pygame.SRCALPHA)
            pygame.draw.rect(raw_image, RED, (0, 0, CARD_WIDTH, CARD_HEIGHT), border_radius=9)
            pygame.draw.rect(raw_image, WHITE, (0, 0, CARD_WIDTH, CARD_HEIGHT), 2, border_radius=9)

        self.image = pygame.transform.smoothscale(raw_image, (CARD_WIDTH, CARD_HEIGHT))
        self.rect = self.image.get_rect()
        self.rank, self.suit = self._parse_filename(filename)
        self.rank_value = self._get_rank_value()

    def _parse_filename(self, filename):
        name = filename.replace(".png", "").lower()
        suit_map = {"hearts": "H", "diamonds": "D", "clubs": "C", "spades": "S"}

        if "_of_" in name:
            rank_part, suit_name = name.split("_of_", 1)
            suit = suit_map.get(suit_name, "S")
            rank_map = {"ace": "A", "jack": "J", "queen": "Q", "king": "K"}
            rank = rank_map.get(rank_part, rank_part)
            return rank, suit
        return "2", "H"

    def _get_rank_value(self):
        rank_map = {
            "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8,
            "9": 9, "10": 10, "J": 11, "Q": 12, "K": 13, "A": 14,
        }
        return rank_map.get(self.rank, 0)

    def draw(self, surface, x, y, selected=False, facedown=False):
        if selected:
            y -= 12
        rect = pygame.Rect(x, y, CARD_WIDTH, CARD_HEIGHT)
        shadow = pygame.Rect(x + 3, y + 5, CARD_WIDTH, CARD_HEIGHT)
        pygame.draw.rect(surface, (7, 18, 16), shadow, border_radius=10)

        if facedown:
            pygame.draw.rect(surface, (31, 73, 66), rect, border_radius=10)
            pygame.draw.rect(surface, MINT, rect.inflate(-9, -9), 1, border_radius=8)
            pygame.draw.rect(surface, (48, 100, 87), rect.inflate(-17, -17), 1, border_radius=6)
            mark = font_medium.render("♠", True, MINT)
            surface.blit(mark, mark.get_rect(center=rect.center))
        else:
            surface.blit(self.image, rect)
            border_color = YELLOW if selected else (222, 228, 218)
            pygame.draw.rect(surface, border_color, rect, 2 if selected else 1, border_radius=9)

        if selected:
            pygame.draw.rect(surface, YELLOW, rect.inflate(6, 6), 2, border_radius=11)


class Deck:
    CARD_FILENAMES = [
        f"{rank}_of_{suit}.png"
        for rank in [
            "2", "3", "4", "5", "6", "7", "8", "9", "10",
            "jack", "queen", "king", "ace",
        ]
        for suit in ["hearts", "diamonds", "clubs", "spades"]
    ]

    def __init__(self):
        self._all_cards = [
            Card(filename)
            for filename in self.CARD_FILENAMES
            if (Path("assets") / filename).exists()
        ]
        self.cards = list(self._all_cards)

    def reset_and_shuffle(self):
        self.cards = list(self._all_cards)
        random.shuffle(self.cards)

    def deal(self, num_cards):
        dealt = []
        for _ in range(num_cards):
            if self.cards:
                dealt.append(self.cards.pop())
        return dealt


def evaluate_hand(cards):
    """
    Evaluates a 5-card poker hand and returns (rank, tie_breaker).
    Rank: 0=High Card, 1=Pair, 2=Two Pair, 3=Three of a Kind,
          4=Straight, 5=Flush, 6=Full House, 7=Four of a Kind, 8=Straight Flush
    """
    if len(cards) != 5:
        return (0, [])

    ranks = [c.rank_value for c in cards]
    suits = [c.suit for c in cards]

    is_flush = len(set(suits)) == 1
    sorted_ranks = sorted(ranks)
    is_regular_straight = (sorted_ranks[-1] - sorted_ranks[0] == 4) and (len(set(sorted_ranks)) == 5)
    is_wheel_straight = sorted_ranks == [2, 3, 4, 5, 14]
    is_straight = is_regular_straight or is_wheel_straight

    straight_high = 5 if is_wheel_straight else max(ranks)
    desc_ranks = sorted(ranks, reverse=True)

    # Order tie-breakers by frequency descending, then rank descending
    rank_counts = Counter(ranks)
    freq_tiebreaker = [
        rank for rank, _ in sorted(
            rank_counts.items(),
            key=lambda item: (item[1], item[0]),
            reverse=True,
        )
    ]
    counts = sorted(rank_counts.values(), reverse=True)

    if is_straight and is_flush:
        return (8, [straight_high])
    if counts == [4, 1]:
        return (7, freq_tiebreaker)
    if counts == [3, 2]:
        return (6, freq_tiebreaker)
    if is_flush:
        return (5, desc_ranks)
    if is_straight:
        return (4, [straight_high])
    if counts == [3, 1, 1]:
        return (3, freq_tiebreaker)
    if counts == [2, 2, 1]:
        return (2, freq_tiebreaker)
    if counts == [2, 1, 1, 1]:
        return (1, freq_tiebreaker)
    return (0, desc_ranks)


def get_hand_name(rank):
    names = {
        0: "High Card",
        1: "One Pair",
        2: "Two Pair",
        3: "Three of a Kind",
        4: "Straight",
        5: "Flush",
        6: "Full House",
        7: "Four of a Kind",
        8: "Straight Flush",
    }
    return names.get(rank, "Unknown")


def get_hand_details(cards):
    if len(cards) != 5:
        return "Invalid hand"

    ranks = [c.rank_value for c in cards]
    suits = [c.suit for c in cards]
    rank_counts = Counter(ranks)
    rank_names = {
        2: "2", 3: "3", 4: "4", 5: "5", 6: "6", 7: "7", 8: "8",
        9: "9", 10: "10", 11: "J", 12: "Q", 13: "K", 14: "A",
    }

    details = ["Cards: " + ", ".join(f"{rank_names[c.rank_value]}{c.suit}" for c in cards)]

    for rank_val, count in rank_counts.most_common():
        if count == 4:
            details.append(f"Four {rank_names[rank_val]}s!")
        elif count == 3:
            details.append(f"Three {rank_names[rank_val]}s")
        elif count == 2:
            details.append(f"Pair of {rank_names[rank_val]}s")

    if len(set(suits)) == 1:
        details.append(f"All {suits[0]} (Flush!)")

    sorted_ranks = sorted(ranks)
    is_straight = (
        (sorted_ranks[-1] - sorted_ranks[0] == 4 and len(set(sorted_ranks)) == 5)
        or sorted_ranks == [2, 3, 4, 5, 14]
    )
    if is_straight:
        details.append("Sequential ranks (Straight!)")

    return "\n".join(details)


class Button:
    def __init__(self, x, y, width, height, text, color=GRAY, active=False):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hovered = False
        self.active = active

    def draw(self, surface):
        color = tuple(min(channel + 18, 255) for channel in self.color) if self.hovered else self.color
        pygame.draw.rect(surface, (8, 17, 16), self.rect.move(0, 3), border_radius=10)
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        pygame.draw.rect(
            surface,
            YELLOW if self.active else OUTLINE,
            self.rect,
            2 if self.active else 1,
            border_radius=10,
        )
        text_surf = font_tiny.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def check_hover(self, pos):
        self.hovered = self.rect.collidepoint(pos)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)


class PokerGame:
    def __init__(self):
        self.difficulty = Difficulty.EASY
        self.phase = "BETTING"  # BETTING, DRAWING, SHOWDOWN
        self.deck = Deck()
        self.player_hand = []
        self.cpu_hand = []
        self.player_selected = set()
        self.result_message = ""
        self.status_hint = ""

        self.player_chips = 10
        self.cpu_chips = 10
        self.current_bet = 0
        self.player_bet = 0
        self.cpu_bet = 0

        self.player_hand_rank = (0, [])
        self.cpu_hand_rank = (0, [])
        self.player_details = ""
        self.cpu_details = ""
        self.comparison_text = ""

        self.deal_button = Button(34, 680, 110, 48, "NEW HAND", BLUE)
        self.draw_button = Button(154, 680, 110, 48, "DRAW", BLUE)
        self.bet_1_button = Button(280, 680, 82, 48, "BET 1", GRAY)
        self.bet_5_button = Button(372, 680, 82, 48, "BET 5", GRAY)
        self.check_button = Button(464, 680, 96, 48, "CHECK", GRAY)
        self.easy_button = Button(1320, 27, 82, 34, "EASY", GRAY)
        self.hard_button = Button(1410, 27, 82, 34, "HARD", GRAY)

        self.deal_new_game()

    def deal_new_game(self):
        if self.player_chips <= 0 or self.cpu_chips <= 0:
            self.player_chips = 10
            self.cpu_chips = 10

        self.deck.reset_and_shuffle()
        self.player_hand = self.deck.deal(5)
        self.cpu_hand = self.deck.deal(5)
        self.player_selected = set()
        self.current_bet = 0
        self.player_bet = 0
        self.cpu_bet = 0
        self.phase = "BETTING"
        self.result_message = ""
        self.status_hint = ""

    def toggle_difficulty(self, new_difficulty):
        self.difficulty = new_difficulty

    def player_bet_chips(self, amount):
        if self.phase != "BETTING":
            return
        if amount > self.player_chips:
            self.status_hint = f"Not enough chips for BET {amount}"
            return

        self.status_hint = ""
        self.player_bet = amount
        self.player_chips -= amount
        self.current_bet = amount
        self._resolve_cpu_match_and_draw()

    def player_check(self):
        if self.phase != "BETTING":
            return
        self.status_hint = ""
        self._resolve_cpu_match_and_draw()

    def _resolve_cpu_match_and_draw(self):
        if self.current_bet > self.cpu_chips:
            self.cpu_bet = self.cpu_chips
            self.cpu_chips = 0
        else:
            self.cpu_bet = self.current_bet
            self.cpu_chips -= self.current_bet

        self.phase = "DRAWING"

    def player_select_card(self, card_index):
        if card_index in self.player_selected:
            self.player_selected.remove(card_index)
            self.status_hint = ""
        elif len(self.player_selected) < MAX_DISCARDS:
            self.player_selected.add(card_index)
            self.status_hint = ""
        else:
            self.status_hint = f"Max {MAX_DISCARDS} discards"

    def player_draw(self):
        if self.phase != "DRAWING":
            return

        for idx in sorted(self.player_selected, reverse=True):
            if self.deck.cards:
                self.player_hand[idx] = self.deck.cards.pop()

        self.player_selected = set()
        self.status_hint = ""
        self.cpu_draw()
        self.showdown()

    def cpu_draw(self):
        if self.difficulty == Difficulty.EASY:
            num_to_discard = random.randint(0, MAX_DISCARDS)
            indices_to_discard = random.sample(range(5), num_to_discard)
        else:
            indices_to_discard = self._cpu_smart_draw()

        for idx in sorted(indices_to_discard, reverse=True):
            if self.deck.cards:
                self.cpu_hand[idx] = self.deck.cards.pop()

    def _cpu_smart_draw(self):
        rank_counts = Counter(c.rank_value for c in self.cpu_hand)
        discard_indices = [
            i for i, card in enumerate(self.cpu_hand)
            if rank_counts[card.rank_value] < 2
        ]

        if len(discard_indices) == 5:
            sorted_by_value = sorted(range(5), key=lambda i: self.cpu_hand[i].rank_value)
            discard_indices = sorted_by_value[:MAX_DISCARDS]

        return discard_indices[:MAX_DISCARDS]

    def showdown(self):
        self.phase = "SHOWDOWN"

        self.player_hand_rank = evaluate_hand(self.player_hand)
        self.cpu_hand_rank = evaluate_hand(self.cpu_hand)
        self.player_details = get_hand_details(self.player_hand)
        self.cpu_details = get_hand_details(self.cpu_hand)

        pot = self.player_bet + self.cpu_bet
        player_name = get_hand_name(self.player_hand_rank[0])
        cpu_name = get_hand_name(self.cpu_hand_rank[0])

        self.comparison_text = (
            f"Your Hand: {player_name} (Rank {self.player_hand_rank[0]})  |  "
            f"CPU Hand: {cpu_name} (Rank {self.cpu_hand_rank[0]})  |  "
        )

        if self.player_hand_rank > self.cpu_hand_rank:
            self.result_message = f"YOU WIN! +{pot} chips"
            self.player_chips += pot
            self.comparison_text += f"Winner: YOU ({player_name} beats {cpu_name})"
        elif self.cpu_hand_rank > self.player_hand_rank:
            self.result_message = f"YOU LOSE! -{self.player_bet} chips"
            self.cpu_chips += pot
            self.comparison_text += f"Winner: CPU ({cpu_name} beats {player_name})"
        else:
            self.result_message = "TIE! Push"
            self.player_chips += self.player_bet
            self.cpu_chips += self.cpu_bet
            self.comparison_text += "Result: TIE (same hand rank)"

    def draw(self):
        screen.fill(BLACK)
        pygame.draw.rect(screen, GREEN, (0, 0, SCREEN_WIDTH, 78))
        pygame.draw.line(screen, OUTLINE, (0, 77), (SCREEN_WIDTH, 77), 1)

        brand = font_medium.render("FIVE CARD DRAW", True, WHITE)
        subtitle = font_tiny.render("POKER ROOM  /  SINGLE PLAYER", True, LIGHT_GRAY)
        screen.blit(brand, (34, 12))
        screen.blit(subtitle, (36, 43))

        self._draw_stat_card(430, 14, 146, "YOUR CHIPS", self.player_chips, MINT)
        self._draw_stat_card(588, 14, 146, "CPU CHIPS", self.cpu_chips, WHITE)
        self._draw_stat_card(746, 14, 146, "POT", self.player_bet + self.cpu_bet, YELLOW)

        difficulty_label = font_tiny.render("DIFFICULTY", True, LIGHT_GRAY)
        screen.blit(difficulty_label, (1230, 11))
        self.easy_button.draw(screen)
        self.hard_button.draw(screen)

        table_rect = pygame.Rect(24, 92, 738, 566)
        pygame.draw.rect(screen, SURFACE, table_rect, border_radius=20)
        pygame.draw.rect(screen, OUTLINE, table_rect, 1, border_radius=20)

        phase_label = {
            "BETTING": "PLACE YOUR BET",
            "DRAWING": "SELECT CARDS TO DISCARD",
            "SHOWDOWN": "HAND REVEAL",
        }.get(self.phase, self.phase)
        self._draw_pill(screen, 48, 110, phase_label, YELLOW)

        cpu_label = font_tiny.render("OPPONENT", True, LIGHT_GRAY)
        screen.blit(cpu_label, (60, 143))
        for i, card in enumerate(self.cpu_hand):
            x = CPU_CARD_X + i * (CARD_WIDTH + CARD_GAP)
            y = CPU_CARD_Y
            is_revealed = self.phase == "SHOWDOWN"
            card.draw(screen, x, y, facedown=not is_revealed)

        pygame.draw.line(screen, OUTLINE, (52, 330), (734, 330), 1)
        bet_text = font_tiny.render(f"CURRENT BET  {self.current_bet} CHIPS", True, YELLOW)
        screen.blit(bet_text, (60, 347))
        player_label = font_tiny.render("YOUR HAND", True, LIGHT_GRAY)
        screen.blit(player_label, (60, 369))
        for i, card in enumerate(self.player_hand):
            x = PLAYER_CARD_X + i * (CARD_WIDTH + CARD_GAP)
            y = PLAYER_CARD_Y
            selected = i in self.player_selected
            card.draw(screen, x, y, selected=selected, facedown=False)

        if self.phase == "DRAWING":
            selected_text = f"{len(self.player_selected)}/{MAX_DISCARDS} selected"
            selected_surf = font_tiny.render(selected_text, True, YELLOW)
            screen.blit(selected_surf, (615, 369))

        self.deal_button.draw(screen)
        if self.phase == "BETTING":
            self.bet_1_button.draw(screen)
            self.bet_5_button.draw(screen)
            self.check_button.draw(screen)
            hint = self.status_hint or "Choose a wager to enter the draw"
            hint_color = RED if self.status_hint else LIGHT_GRAY
            screen.blit(font_tiny.render(hint, True, hint_color), (578, 696))
        elif self.phase == "DRAWING":
            self.draw_button.draw(screen)
            hint = self.status_hint or f"Select up to {MAX_DISCARDS} cards, then draw"
            hint_color = YELLOW if self.status_hint else LIGHT_GRAY
            screen.blit(font_tiny.render(hint, True, hint_color), (578, 696))

        if self.phase == "SHOWDOWN" and self.result_message:
            result_color = (
                MINT if "WIN" in self.result_message
                else RED if "LOSE" in self.result_message
                else YELLOW
            )
            result_text = font_medium.render(self.result_message, True, result_color)
            result_rect = result_text.get_rect(center=(393, 562))
            screen.blit(result_text, result_rect)

        self._draw_analysis_panel()
        pygame.display.flip()

    def _draw_stat_card(self, x, y, width, label, value, accent):
        rect = pygame.Rect(x, y, width, 52)
        pygame.draw.rect(screen, SURFACE, rect, border_radius=10)
        pygame.draw.rect(screen, OUTLINE, rect, 1, border_radius=10)
        screen.blit(font_tiny.render(label, True, LIGHT_GRAY), (x + 12, y + 7))
        screen.blit(font_medium.render(str(value), True, accent), (x + 12, y + 23))

    def _draw_pill(self, surface, x, y, text, accent):
        label = font_tiny.render(text, True, accent)
        rect = pygame.Rect(x, y, label.get_width() + 22, 25)
        pygame.draw.rect(surface, SURFACE_LIGHT, rect, border_radius=12)
        surface.blit(label, (x + 11, y + 5))

    def _draw_wrapped(self, text, x, y, max_width, color=WHITE, font=font_small, line_gap=5):
        words = text.split()
        line = ""
        for word in words:
            candidate = f"{line} {word}".strip()
            if line and font.size(candidate)[0] > max_width:
                screen.blit(font.render(line, True, color), (x, y))
                y += font.get_linesize() + line_gap
                line = word
            else:
                line = candidate
        if line:
            screen.blit(font.render(line, True, color), (x, y))
            y += font.get_linesize() + line_gap
        return y

    def _draw_analysis_panel(self):
        panel_rect = pygame.Rect(786, 92, 710, 566)
        pygame.draw.rect(screen, SURFACE, panel_rect, border_radius=20)
        pygame.draw.rect(screen, OUTLINE, panel_rect, 1, border_radius=20)

        screen.blit(font_medium.render("HAND ANALYSIS", True, WHITE), (814, 111))
        screen.blit(font_tiny.render("LIVE TABLE READOUT", True, LIGHT_GRAY), (814, 143))
        pygame.draw.line(screen, OUTLINE, (814, 169), (1468, 169), 1)

        if self.phase == "SHOWDOWN":
            player_name = get_hand_name(self.player_hand_rank[0])
            cpu_name = get_hand_name(self.cpu_hand_rank[0])
            self._draw_hand_summary(814, 188, 318, "YOUR HAND", player_name, self.player_details, MINT)
            self._draw_hand_summary(1145, 188, 323, "OPPONENT", cpu_name, self.cpu_details, RED)

            comparison_rect = pygame.Rect(814, 372, 654, 254)
            pygame.draw.rect(screen, SURFACE_LIGHT, comparison_rect, border_radius=14)
            pygame.draw.rect(screen, OUTLINE, comparison_rect, 1, border_radius=14)
            screen.blit(font_tiny.render("ROUND RESULT", True, YELLOW), (834, 390))
            self._draw_wrapped(self.comparison_text, 834, 421, 610, WHITE, font_small, 8)
            result_color = (
                MINT if "WIN" in self.result_message
                else RED if "LOSE" in self.result_message
                else YELLOW
            )
            self._draw_wrapped(self.result_message, 834, 546, 610, result_color, font_medium, 5)
        else:
            current_rank = evaluate_hand(self.player_hand)
            self._draw_hand_summary(
                814, 188, 654, "YOUR CURRENT HAND",
                get_hand_name(current_rank[0]), get_hand_details(self.player_hand), MINT,
            )
            screen.blit(
                font_tiny.render("OPPONENT'S CARDS STAY HIDDEN UNTIL SHOWDOWN", True, LIGHT_GRAY),
                (814, 362),
            )
            pygame.draw.line(screen, OUTLINE, (814, 390), (1468, 390), 1)
            screen.blit(font_tiny.render("POKER HAND RANKINGS", True, YELLOW), (814, 410))

            rankings = [
                "Straight Flush", "Four of a Kind", "Full House",
                "Flush", "Straight", "Three of a Kind",
                "Two Pair", "One Pair", "High Card",
            ]
            for index, name in enumerate(rankings):
                column = index // 5
                row = index % 5
                x = 814 + column * 320
                y = 443 + row * 36
                rank_value = 8 - index
                color = YELLOW if index == 0 else LIGHT_GRAY
                rank_badge = pygame.Rect(x, y, 28, 25)
                pygame.draw.rect(screen, SURFACE_LIGHT, rank_badge, border_radius=7)
                screen.blit(font_tiny.render(str(rank_value), True, color), (x + 10, y + 5))
                screen.blit(font_small.render(name, True, WHITE), (x + 40, y + 3))

    def _draw_hand_summary(self, x, y, width, heading, rank_name, details, accent):
        rect = pygame.Rect(x, y, width, 164)
        pygame.draw.rect(screen, SURFACE_LIGHT, rect, border_radius=14)
        pygame.draw.rect(screen, OUTLINE, rect, 1, border_radius=14)
        screen.blit(font_tiny.render(heading, True, accent), (x + 18, y + 15))
        screen.blit(font_medium.render(rank_name, True, WHITE), (x + 18, y + 40))
        detail_y = y + 79
        for line in details.splitlines():
            detail_y = self._draw_wrapped(line, x + 18, detail_y, width - 36, LIGHT_GRAY, font_tiny, 2)


# Main game loop
game = PokerGame()
running = True
mouse_pos = (0, 0)

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEMOTION:
            mouse_pos = event.pos
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if game.easy_button.is_clicked(mouse_pos):
                game.toggle_difficulty(Difficulty.EASY)
            elif game.hard_button.is_clicked(mouse_pos):
                game.toggle_difficulty(Difficulty.HARD)
            elif game.deal_button.is_clicked(mouse_pos):
                game.deal_new_game()
            elif game.phase == "BETTING":
                if game.bet_1_button.is_clicked(mouse_pos):
                    game.player_bet_chips(1)
                elif game.bet_5_button.is_clicked(mouse_pos):
                    game.player_bet_chips(5)
                elif game.check_button.is_clicked(mouse_pos):
                    game.player_check()
            elif game.phase == "DRAWING":
                if game.draw_button.is_clicked(mouse_pos):
                    game.player_draw()
                else:
                    for i in range(5):
                        card_x = PLAYER_CARD_X + i * (CARD_WIDTH + CARD_GAP)
                        card_y = PLAYER_CARD_Y - 12
                        card_rect = pygame.Rect(card_x, card_y, CARD_WIDTH, CARD_HEIGHT + 12)
                        if card_rect.collidepoint(mouse_pos):
                            game.player_select_card(i)

    game.easy_button.check_hover(mouse_pos)
    game.hard_button.check_hover(mouse_pos)
    game.easy_button.active = game.difficulty == Difficulty.EASY
    game.hard_button.active = game.difficulty == Difficulty.HARD
    game.deal_button.check_hover(mouse_pos)
    game.draw_button.check_hover(mouse_pos)
    game.bet_1_button.check_hover(mouse_pos)
    game.bet_5_button.check_hover(mouse_pos)
    game.check_button.check_hover(mouse_pos)

    game.draw()
    clock.tick(60)

pygame.quit()
