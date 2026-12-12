from collections import Counter
from enum import Enum
from itertools import combinations
from pathlib import Path
import random
import pygame

# Initialize pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 1520
SCREEN_HEIGHT = 750
MAX_DISCARDS = 3
STARTING_CHIPS = 20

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
pygame.display.set_caption("Poker & Card Room — Multi-Variant Suite")
clock = pygame.time.Clock()
font_large = pygame.font.SysFont("segoeui", 36, bold=True)
font_medium = pygame.font.SysFont("segoeui", 24, bold=True)
font_small = pygame.font.SysFont("segoeui", 16)
font_tiny = pygame.font.SysFont("segoeui", 13)

CARD_WIDTH = 84
CARD_HEIGHT = 126
CARD_GAP = 12
PLAYER_CARD_X = 72
PLAYER_CARD_Y = 438
CPU_CARD_X = 72
CPU_CARD_Y = 160
BOARD_CARD_X = 72
BOARD_CARD_Y = 300


class Difficulty(Enum):
    EASY = 1
    HARD = 2


class GameVariant(Enum):
    FIVE_DRAW = "5-CARD DRAW"
    VIDEO_POKER = "VIDEO POKER"
    TRIPLE_DRAW_27 = "2-7 TRIPLE DRAW"
    FIVE_STUD = "5-CARD STUD"
    HOLDEM = "TEXAS HOLD'EM"
    THREE_CARD = "3-CARD POKER"
    BLACKJACK = "BLACKJACK (21)"


VARIANT_SHORT_LABELS = {
    GameVariant.FIVE_DRAW: "5-DRAW",
    GameVariant.VIDEO_POKER: "VIDEO",
    GameVariant.TRIPLE_DRAW_27: "2-7 LOW",
    GameVariant.FIVE_STUD: "5-STUD",
    GameVariant.HOLDEM: "HOLD'EM",
    GameVariant.THREE_CARD: "3-CARD",
    GameVariant.BLACKJACK: "21",
}

VIDEO_POKER_PAYTABLE = [
    ("Royal Flush", 250),
    ("Straight Flush", 50),
    ("Four of a Kind", 25),
    ("Full House", 9),
    ("Flush", 6),
    ("Straight", 4),
    ("Three of a Kind", 3),
    ("Two Pair", 2),
    ("Jacks or Better", 1),
]

THREE_CARD_PAIR_PLUS = [
    ("Straight Flush", 40),
    ("Three of a Kind", 30),
    ("Straight", 6),
    ("Flush", 3),
    ("Pair", 1),
]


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

    def draw(self, surface, x, y, selected=False, hovered=False, facedown=False, badge_text=None):
        if selected:
            y -= 12
        elif hovered:
            y -= 5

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
            border_color = YELLOW if selected else (MINT if hovered else (222, 228, 218))
            pygame.draw.rect(surface, border_color, rect, 2 if (selected or hovered) else 1, border_radius=9)

        if selected:
            pygame.draw.rect(surface, YELLOW, rect.inflate(6, 6), 2, border_radius=11)

        if badge_text:
            badge = pygame.Rect(x + 12, y + CARD_HEIGHT - 22, CARD_WIDTH - 24, 18)
            pygame.draw.rect(surface, BLACK, badge, border_radius=5)
            pygame.draw.rect(surface, YELLOW, badge, 1, border_radius=5)
            lbl = font_tiny.render(badge_text, True, YELLOW)
            surface.blit(lbl, lbl.get_rect(center=badge.center))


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


def blackjack_card_value(card):
    if card.rank_value == 14:
        return 11
    if card.rank_value >= 10:
        return 10
    return card.rank_value


def evaluate_blackjack_hand(cards):
    """Returns (total, is_soft, is_bust, is_natural_blackjack)."""
    total = 0
    aces = 0
    for card in cards:
        if card.rank_value == 14:
            total += 11
            aces += 1
        elif card.rank_value >= 10:
            total += 10
        else:
            total += card.rank_value

    while total > 21 and aces > 0:
        total -= 10
        aces -= 1

    is_soft = aces > 0 and total <= 21
    is_bust = total > 21
    is_natural = len(cards) == 2 and total == 21
    return total, is_soft, is_bust, is_natural


def format_blackjack_total(cards, natural_allowed=True):
    if not cards:
        return "0"
    total, is_soft, is_bust, is_natural = evaluate_blackjack_hand(cards)
    if natural_allowed and is_natural:
        return "21 (Blackjack!)"
    if is_bust:
        return f"{total} (Bust)"
    if is_soft:
        low_total = total - 10
        return f"{low_total}/{total} (Soft {total})"
    return str(total)


def evaluate_hand(cards):
    """
    Standard 5-card high poker evaluator.
    Returns (rank, tie_breaker) where higher tuple always wins.
    0=High Card, 1=Pair, 2=Two Pair, 3=Three of a Kind,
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


def evaluate_27_lowball(cards):
    """
    2-7 Triple Draw Lowball evaluator.
    Aces are always high (14), straights and flushes count against the hand.
    Returns a score tuple where LOWER is better (7-5-4-3-2 unsuited is best).
    """
    if len(cards) != 5:
        return (99, [])

    ranks = [c.rank_value for c in cards]
    suits = [c.suit for c in cards]

    is_flush = len(set(suits)) == 1
    sorted_ranks = sorted(ranks)
    is_straight = (sorted_ranks[-1] - sorted_ranks[0] == 4) and (len(set(sorted_ranks)) == 5)

    desc_ranks = sorted(ranks, reverse=True)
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
        return (8, [max(ranks)])
    if counts == [4, 1]:
        return (7, freq_tiebreaker)
    if counts == [3, 2]:
        return (6, freq_tiebreaker)
    if is_flush:
        return (5, desc_ranks)
    if is_straight:
        return (4, [max(ranks)])
    if counts == [3, 1, 1]:
        return (3, freq_tiebreaker)
    if counts == [2, 2, 1]:
        return (2, freq_tiebreaker)
    if counts == [2, 1, 1, 1]:
        return (1, freq_tiebreaker)
    return (0, desc_ranks)


def evaluate_best_holdem(hole_cards, board_cards):
    """Best 5-card hand from hole + community cards."""
    pool = hole_cards + board_cards
    if len(pool) < 5:
        return (0, sorted((c.rank_value for c in pool), reverse=True)), list(pool)

    best_score = (-1, [])
    best_five = []
    for combo in combinations(pool, 5):
        score = evaluate_hand(combo)
        if score > best_score:
            best_score = score
            best_five = list(combo)
    return best_score, best_five


def evaluate_three_card_hand(cards):
    """
    3-Card Poker evaluator.
    Ranks: 0=High Card, 1=Pair, 2=Flush, 3=Straight, 4=Three of a Kind, 5=Straight Flush
    """
    if len(cards) != 3:
        return (0, [])

    ranks = [c.rank_value for c in cards]
    suits = [c.suit for c in cards]
    is_flush = len(set(suits)) == 1
    sorted_ranks = sorted(ranks)
    is_wheel = sorted_ranks == [2, 3, 14]
    is_straight = (
        (sorted_ranks[-1] - sorted_ranks[0] == 2 and len(set(sorted_ranks)) == 3)
        or is_wheel
    )
    straight_high = 3 if is_wheel else max(ranks)

    rank_counts = Counter(ranks)
    freq_tiebreaker = [
        rank for rank, _ in sorted(
            rank_counts.items(),
            key=lambda item: (item[1], item[0]),
            reverse=True,
        )
    ]
    counts = sorted(rank_counts.values(), reverse=True)
    desc_ranks = sorted(ranks, reverse=True)

    if is_straight and is_flush:
        return (5, [straight_high])
    if counts == [3]:
        return (4, freq_tiebreaker)
    if is_straight:
        return (3, [straight_high])
    if is_flush:
        return (2, desc_ranks)
    if counts == [2, 1]:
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


def get_three_card_hand_name(rank):
    names = {
        0: "High Card",
        1: "Pair",
        2: "Flush",
        3: "Straight",
        4: "Three of a Kind",
        5: "Straight Flush",
    }
    return names.get(rank, "Unknown")


def get_video_poker_payout(cards):
    """Returns (hand_label, multiplier) for Jacks or Better."""
    rank, tie = evaluate_hand(cards)
    if rank == 8:
        if tie == [14]:
            return "Royal Flush", 250
        return "Straight Flush", 50
    if rank == 7:
        return "Four of a Kind", 25
    if rank == 6:
        return "Full House", 9
    if rank == 5:
        return "Flush", 6
    if rank == 4:
        return "Straight", 4
    if rank == 3:
        return "Three of a Kind", 3
    if rank == 2:
        return "Two Pair", 2
    if rank == 1 and tie and tie[0] >= 11:
        return "Jacks or Better", 1
    if rank == 1:
        return "Low Pair (No Pay)", 0
    return "High Card (No Pay)", 0


def format_cards(cards):
    rank_names = {
        2: "2", 3: "3", 4: "4", 5: "5", 6: "6", 7: "7", 8: "8",
        9: "9", 10: "10", 11: "J", 12: "Q", 13: "K", 14: "A",
    }
    return ", ".join(f"{rank_names[c.rank_value]}{c.suit}" for c in cards)


def get_hand_details(cards, variant=GameVariant.FIVE_DRAW, natural_allowed=True):
    if not cards:
        return "No cards dealt"

    ranks = [c.rank_value for c in cards]
    suits = [c.suit for c in cards]
    rank_counts = Counter(ranks)
    rank_names = {
        2: "2", 3: "3", 4: "4", 5: "5", 6: "6", 7: "7", 8: "8",
        9: "9", 10: "10", 11: "J", 12: "Q", 13: "K", 14: "A",
    }

    details = [f"Cards: {format_cards(cards)}"]

    if variant == GameVariant.BLACKJACK:
        details.append(f"Total: {format_blackjack_total(cards, natural_allowed=natural_allowed)}")
        return "\n".join(details)

    if variant == GameVariant.TRIPLE_DRAW_27 and len(cards) == 5:
        score = evaluate_27_lowball(cards)
        if score[0] == 0:
            high_card = rank_names[score[1][0]]
            details.append(f"{high_card}-Low (Clean Lowball)")
        else:
            details.append(f"Penalty Hand: {get_hand_name(score[0])}")
        return "\n".join(details)

    if variant == GameVariant.THREE_CARD and len(cards) == 3:
        score = evaluate_three_card_hand(cards)
        details.append(f"Rank: {get_three_card_hand_name(score[0])}")
        return "\n".join(details)

    for rank_val, count in rank_counts.most_common():
        if count == 4:
            details.append(f"Four {rank_names[rank_val]}s!")
        elif count == 3:
            details.append(f"Three {rank_names[rank_val]}s")
        elif count == 2:
            details.append(f"Pair of {rank_names[rank_val]}s")

    if len(cards) == 5 and len(set(suits)) == 1:
        details.append(f"All {suits[0]} (Flush!)")

    if len(cards) == 5:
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
        self.variant = GameVariant.FIVE_DRAW
        self.difficulty = Difficulty.EASY
        self.phase = "BETTING"  # BETTING, DRAWING, PLAYER_TURN, SHOWDOWN
        self.deck = Deck()

        self.player_hand = []
        self.split_hand = None
        self.split_bet = 0
        self.active_bj_hand = 0  # 0 = main hand, 1 = split hand
        self.was_split = False

        self.cpu_hand = []
        self.community_cards = []
        self.player_selected = set()
        self.hovered_card_idx = None

        self.result_message = ""
        self.status_hint = ""
        self.draw_round = 1
        self.max_draw_rounds = 1

        self.player_chips = STARTING_CHIPS
        self.cpu_chips = STARTING_CHIPS
        self.current_bet = 0
        self.player_bet = 0
        self.cpu_bet = 0

        # Session telemetry per variant
        self.session_stats = {
            var: {"hands": 0, "wins": 0, "streak": 0, "best_streak": 0}
            for var in GameVariant
        }

        self.player_hand_rank = (0, [])
        self.cpu_hand_rank = (0, [])
        self.player_details = ""
        self.cpu_details = ""
        self.comparison_text = ""

        # Variant selector buttons across top bar
        self.variant_buttons = {}
        start_x = 344
        btn_w = 64
        btn_gap = 5
        for idx, var in enumerate(GameVariant):
            self.variant_buttons[var] = Button(
                start_x + idx * (btn_w + btn_gap),
                27,
                btn_w,
                34,
                VARIANT_SHORT_LABELS[var],
                GRAY,
            )

        # Action buttons at bottom
        self.deal_button = Button(34, 680, 110, 48, "NEW HAND", BLUE)
        self.draw_button = Button(154, 680, 110, 48, "DRAW", BLUE)
        self.bet_1_button = Button(280, 680, 82, 48, "BET 1", GRAY)
        self.bet_5_button = Button(372, 680, 82, 48, "BET 5", GRAY)
        self.check_button = Button(464, 680, 96, 48, "CHECK", GRAY)

        # Difficulty buttons
        self.easy_button = Button(1330, 27, 78, 34, "EASY", GRAY)
        self.hard_button = Button(1414, 27, 78, 34, "HARD", GRAY)

        self.deal_new_game()

    def reset_bankrolls(self):
        self.player_chips = STARTING_CHIPS
        self.cpu_chips = STARTING_CHIPS

    def set_variant(self, new_variant):
        if self.variant != new_variant:
            self.variant = new_variant
            self.reset_bankrolls()
            self.deal_new_game()

    def toggle_difficulty(self, new_difficulty):
        self.difficulty = new_difficulty

    def _record_outcome(self, outcome):
        """outcome: 'win', 'loss', or 'push'"""
        stats = self.session_stats[self.variant]
        stats["hands"] += 1
        if outcome == "win":
            stats["wins"] += 1
            stats["streak"] += 1
            stats["best_streak"] = max(stats["best_streak"], stats["streak"])
        elif outcome == "loss":
            stats["streak"] = 0

    def update_card_hover(self, mouse_pos):
        self.hovered_card_idx = None
        if self.phase != "DRAWING":
            return
        for i in range(len(self.player_hand)):
            card_x = PLAYER_CARD_X + i * (CARD_WIDTH + CARD_GAP)
            card_y = PLAYER_CARD_Y - 12
            rect = pygame.Rect(card_x, card_y, CARD_WIDTH, CARD_HEIGHT + 12)
            if rect.collidepoint(mouse_pos):
                self.hovered_card_idx = i
                break

    def _result_color(self):
        if any(token in self.result_message for token in ("WIN", "BLACKJACK!", "+")):
            return MINT
        if any(token in self.result_message for token in ("LOSE", "BUST", "FOLDED", "NO PAY", "DEALER WINS")):
            return RED
        return YELLOW

    def _can_blackjack_split(self):
        return (
            self.variant == GameVariant.BLACKJACK
            and self.phase == "PLAYER_TURN"
            and self.split_hand is None
            and len(self.player_hand) == 2
            and blackjack_card_value(self.player_hand[0]) == blackjack_card_value(self.player_hand[1])
            and self.player_chips >= self.player_bet
        )

    def _can_blackjack_double(self):
        active_cards = self.split_hand if self.active_bj_hand == 1 and self.split_hand is not None else self.player_hand
        active_wager = self.split_bet if self.active_bj_hand == 1 and self.split_hand is not None else self.player_bet
        return (
            self.variant == GameVariant.BLACKJACK
            and self.phase == "PLAYER_TURN"
            and len(active_cards) == 2
            and self.player_chips >= active_wager
        )

    def deal_new_game(self):
        if self.player_chips <= 0 or (
            self.variant not in (GameVariant.VIDEO_POKER, GameVariant.BLACKJACK) and self.cpu_chips <= 0
        ):
            self.reset_bankrolls()

        self.deck.reset_and_shuffle()
        self.player_selected = set()
        self.hovered_card_idx = None
        self.community_cards = []
        self.split_hand = None
        self.split_bet = 0
        self.active_bj_hand = 0
        self.was_split = False
        self.current_bet = 0
        self.player_bet = 0
        self.cpu_bet = 0
        self.result_message = ""
        self.status_hint = ""
        self.draw_round = 1
        self.max_draw_rounds = 3 if self.variant == GameVariant.TRIPLE_DRAW_27 else 1

        if self.variant in (GameVariant.FIVE_DRAW, GameVariant.TRIPLE_DRAW_27):
            self.player_hand = self.deck.deal(5)
            self.cpu_hand = self.deck.deal(5)
            self.phase = "BETTING"
        elif self.variant == GameVariant.VIDEO_POKER:
            self.player_hand = self.deck.deal(5)
            self.cpu_hand = []
            self.phase = "BETTING"
        elif self.variant == GameVariant.FIVE_STUD:
            self.player_hand = self.deck.deal(2)
            self.cpu_hand = self.deck.deal(2)
            self.phase = "BETTING"
        elif self.variant == GameVariant.HOLDEM:
            self.player_hand = self.deck.deal(2)
            self.cpu_hand = self.deck.deal(2)
            self.phase = "BETTING"
        elif self.variant == GameVariant.THREE_CARD:
            self.player_hand = self.deck.deal(3)
            self.cpu_hand = self.deck.deal(3)
            self.phase = "BETTING"
        elif self.variant == GameVariant.BLACKJACK:
            self.player_hand = []
            self.cpu_hand = []
            self.phase = "BETTING"

    def player_bet_chips(self, amount):
        if self.phase == "PLAYER_TURN" and self.variant == GameVariant.BLACKJACK:
            # DOUBLE action on current Blackjack hand
            if not self._can_blackjack_double():
                self.status_hint = "Double requires a 2-card hand and matching chips"
                return

            if self.active_bj_hand == 1 and self.split_hand is not None:
                self.player_chips -= self.split_bet
                self.split_bet *= 2
                self.current_bet = self.player_bet + self.split_bet
                self.split_hand.extend(self.deck.deal(1))
                self._advance_blackjack_hand()
            else:
                self.player_chips -= self.player_bet
                self.player_bet *= 2
                self.current_bet = self.player_bet + self.split_bet
                self.player_hand.extend(self.deck.deal(1))
                self._advance_blackjack_hand()
            return

        if self.phase != "BETTING":
            return

        if self.variant == GameVariant.THREE_CARD and self.player_bet > 0:
            if amount > self.player_chips:
                self.status_hint = f"Need {amount} chips to PLAY"
                return
            self.player_chips -= amount
            self.player_bet += amount
            self.current_bet += amount
            self.showdown()
            return

        if amount > self.player_chips:
            self.status_hint = f"Not enough chips for BET {amount}"
            return

        self.status_hint = ""
        self.player_chips -= amount
        self.player_bet += amount
        self.current_bet += amount

        if self.variant == GameVariant.BLACKJACK:
            self.player_hand = self.deck.deal(2)
            self.cpu_hand = self.deck.deal(2)
            _, _, _, p_nat = evaluate_blackjack_hand(self.player_hand)
            _, _, _, d_nat = evaluate_blackjack_hand(self.cpu_hand)
            if p_nat or d_nat:
                self._resolve_blackjack()
            else:
                self.phase = "PLAYER_TURN"
                self.status_hint = "HIT, STAND, or DOUBLE"
            return

        if self.variant == GameVariant.VIDEO_POKER:
            self.phase = "DRAWING"
            return

        if self.variant == GameVariant.THREE_CARD:
            self.status_hint = "Ante posted — click PLAY or FOLD"
            return

        self._cpu_match_and_advance(amount)

    def blackjack_split(self):
        if not self._can_blackjack_split():
            return
        self.player_chips -= self.player_bet
        self.split_bet = self.player_bet
        self.current_bet = self.player_bet + self.split_bet
        second_card = self.player_hand.pop()
        self.split_hand = [second_card]
        self.player_hand.extend(self.deck.deal(1))
        self.split_hand.extend(self.deck.deal(1))
        self.active_bj_hand = 0
        self.was_split = True
        self.status_hint = "Playing Hand 1 of 2 — HIT or STAND"

    def _advance_blackjack_hand(self):
        if self.split_hand is not None and self.active_bj_hand == 0:
            self.active_bj_hand = 1
            self.status_hint = "Playing Hand 2 of 2 — HIT or STAND"
            return
        self._blackjack_dealer_play()

    def player_check(self):
        if self.phase == "PLAYER_TURN" and self.variant == GameVariant.BLACKJACK:
            self._advance_blackjack_hand()
            return

        if self.phase != "BETTING":
            return

        if self.variant == GameVariant.BLACKJACK:
            self.status_hint = "Place a wager (BET 1 or BET 5) to deal Blackjack"
            return

        if self.variant == GameVariant.VIDEO_POKER:
            self.status_hint = "Place a wager (BET 1 or BET 5) to play Video Poker"
            return

        if self.variant == GameVariant.THREE_CARD:
            if self.player_bet == 0:
                self.status_hint = "Post an Ante (BET 1 or BET 5) first"
            else:
                self.phase = "SHOWDOWN"
                self.result_message = f"FOLDED! -{self.player_bet} chips"
                self.player_details = get_hand_details(self.player_hand, self.variant)
                self.cpu_details = get_hand_details(self.cpu_hand, self.variant)
                self.comparison_text = "You folded your Ante before the Play bet."
                self._record_outcome("loss")
            return

        self.status_hint = ""
        self._cpu_match_and_advance(0)

    def _cpu_match_and_advance(self, player_added):
        if player_added > 0:
            match = min(player_added, self.cpu_chips)
            self.cpu_chips -= match
            self.cpu_bet += match

        if self.variant in (GameVariant.FIVE_DRAW, GameVariant.TRIPLE_DRAW_27):
            self.phase = "DRAWING"
        elif self.variant == GameVariant.FIVE_STUD:
            if len(self.player_hand) < 5:
                self.player_hand.extend(self.deck.deal(1))
                self.cpu_hand.extend(self.deck.deal(1))
                if len(self.player_hand) == 5:
                    self.status_hint = "Final street — bet or check for showdown"
                self.phase = "BETTING"
            else:
                self.showdown()
        elif self.variant == GameVariant.HOLDEM:
            if len(self.community_cards) == 0:
                self.community_cards.extend(self.deck.deal(3))
                self.status_hint = "Flop dealt — bet or check"
                self.phase = "BETTING"
            elif len(self.community_cards) < 5:
                self.community_cards.extend(self.deck.deal(1))
                street = "Turn" if len(self.community_cards) == 4 else "River"
                self.status_hint = f"{street} dealt — bet or check"
                self.phase = "BETTING"
            else:
                self.showdown()

    def player_select_card(self, card_index):
        if self.phase != "DRAWING" or card_index >= len(self.player_hand):
            return

        if self.variant == GameVariant.VIDEO_POKER:
            if card_index in self.player_selected:
                self.player_selected.remove(card_index)
            else:
                self.player_selected.add(card_index)
            self.status_hint = ""
            return

        if card_index in self.player_selected:
            self.player_selected.remove(card_index)
            self.status_hint = ""
        elif len(self.player_selected) < MAX_DISCARDS:
            self.player_selected.add(card_index)
            self.status_hint = ""
        else:
            self.status_hint = f"Max {MAX_DISCARDS} discards"

    def player_draw(self):
        if self.variant == GameVariant.BLACKJACK and self.phase == "PLAYER_TURN":
            target_hand = (
                self.split_hand
                if self.active_bj_hand == 1 and self.split_hand is not None
                else self.player_hand
            )
            target_hand.extend(self.deck.deal(1))
            total, _, is_bust, _ = evaluate_blackjack_hand(target_hand)
            if is_bust or total >= 21:
                self._advance_blackjack_hand()
            else:
                hand_prefix = f"Hand {self.active_bj_hand + 1}: " if self.split_hand is not None else ""
                self.status_hint = f"{hand_prefix}Total {total} — HIT or STAND"
            return

        if self.phase != "DRAWING":
            return

        if self.variant == GameVariant.VIDEO_POKER:
            for idx in range(5):
                if idx not in self.player_selected and self.deck.cards:
                    self.player_hand[idx] = self.deck.cards.pop()
            self.player_selected = set()
            self.hovered_card_idx = None
            self.showdown()
            return

        for idx in sorted(self.player_selected, reverse=True):
            if self.deck.cards:
                self.player_hand[idx] = self.deck.cards.pop()

        self.player_selected = set()
        self.hovered_card_idx = None
        self.status_hint = ""
        self.cpu_draw()

        if self.variant == GameVariant.TRIPLE_DRAW_27 and self.draw_round < self.max_draw_rounds:
            self.draw_round += 1
            self.phase = "BETTING"
            self.status_hint = f"Draw {self.draw_round} of {self.max_draw_rounds} — bet or check"
        else:
            self.showdown()

    def _blackjack_dealer_play(self):
        hands_to_check = [self.player_hand] + ([self.split_hand] if self.split_hand is not None else [])
        any_live_hand = any(not evaluate_blackjack_hand(h)[2] for h in hands_to_check)
        if any_live_hand:
            while True:
                d_total, _, d_bust, _ = evaluate_blackjack_hand(self.cpu_hand)
                if d_bust or d_total >= 17:
                    break
                self.cpu_hand.extend(self.deck.deal(1))
        self._resolve_blackjack()

    def _score_single_bj_hand(self, cards, wager, d_total, d_bust, d_nat, natural_allowed=True):
        p_total, _, p_bust, p_nat = evaluate_blackjack_hand(cards)
        if p_bust:
            return 0, -wager, f"Bust ({p_total})"
        if natural_allowed and p_nat and not d_nat:
            bonus = (wager * 3) // 2
            return wager + bonus, bonus, f"Blackjack (+{bonus})"
        if d_nat and not (natural_allowed and p_nat):
            return 0, -wager, "Dealer Blackjack"
        if d_bust:
            return wager * 2, wager, f"Win (Dealer bust {d_total})"
        if p_total > d_total:
            return wager * 2, wager, f"Win ({p_total} vs {d_total})"
        if d_total > p_total:
            return 0, -wager, f"Lose ({p_total} vs {d_total})"
        return wager, 0, f"Push ({p_total})"

    def _resolve_blackjack(self):
        self.phase = "SHOWDOWN"
        self.status_hint = ""
        natural_allowed = not self.was_split
        self.player_details = get_hand_details(self.player_hand, self.variant, natural_allowed=natural_allowed)
        if self.split_hand is not None:
            self.player_details += "\n" + get_hand_details(self.split_hand, self.variant, natural_allowed=False).replace("Cards:", "Split:")
        self.cpu_details = get_hand_details(self.cpu_hand, self.variant, natural_allowed=True)

        d_total, _, d_bust, d_nat = evaluate_blackjack_hand(self.cpu_hand)
        ret1, net1, desc1 = self._score_single_bj_hand(
            self.player_hand, self.player_bet, d_total, d_bust, d_nat, natural_allowed=natural_allowed
        )
        total_return = ret1
        total_net = net1
        summary_parts = [f"Hand 1: {desc1}" if self.split_hand is not None else desc1]

        if self.split_hand is not None:
            ret2, net2, desc2 = self._score_single_bj_hand(
                self.split_hand, self.split_bet, d_total, d_bust, d_nat, natural_allowed=False
            )
            total_return += ret2
            total_net += net2
            summary_parts.append(f"Hand 2: {desc2}")

        self.player_chips += total_return
        self.comparison_text = "  |  ".join(summary_parts) + f"  |  Dealer: {format_blackjack_total(self.cpu_hand)}"

        if total_net > 0:
            self.result_message = f"YOU WIN! +{total_net} chips"
            self._record_outcome("win")
        elif total_net < 0:
            self.result_message = f"DEALER WINS! {total_net} chips"
            self._record_outcome("loss")
        else:
            self.result_message = "PUSH! Bet Returned"
            self._record_outcome("push")

    def cpu_draw(self):
        if self.difficulty == Difficulty.EASY:
            num_to_discard = random.randint(0, MAX_DISCARDS)
            indices_to_discard = random.sample(range(5), num_to_discard)
        elif self.variant == GameVariant.TRIPLE_DRAW_27:
            indices_to_discard = self._cpu_lowball_draw()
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

    def _cpu_lowball_draw(self):
        """Keep unique cards <= 8; discard pairs and high cards (9..A)."""
        seen_ranks = set()
        discard_indices = []
        for i, card in enumerate(self.cpu_hand):
            if card.rank_value >= 9 or card.rank_value in seen_ranks:
                discard_indices.append(i)
            else:
                seen_ranks.add(card.rank_value)

        discard_indices.sort(key=lambda i: self.cpu_hand[i].rank_value, reverse=True)
        return discard_indices[:MAX_DISCARDS]

    def showdown(self):
        self.phase = "SHOWDOWN"
        self.hovered_card_idx = None
        self.status_hint = ""

        if self.variant == GameVariant.BLACKJACK:
            self._resolve_blackjack()
            return

        if self.variant == GameVariant.VIDEO_POKER:
            self.player_hand_rank = evaluate_hand(self.player_hand)
            self.player_details = get_hand_details(self.player_hand, self.variant)
            hand_label, mult = get_video_poker_payout(self.player_hand)
            payout = self.player_bet * mult
            if payout > 0:
                self.player_chips += payout
                self.result_message = f"{hand_label.upper()}! +{payout} chips ({mult}x)"
                self.comparison_text = f"Hand: {hand_label}  |  Wager: {self.player_bet}  |  Payout: {payout} chips"
                self._record_outcome("win")
            else:
                self.result_message = f"NO PAY ({hand_label})  -{self.player_bet} chips"
                self.comparison_text = f"Hand: {hand_label}  |  Minimum qualifying hand is a Pair of Jacks."
                self._record_outcome("loss")
            return

        if self.variant == GameVariant.TRIPLE_DRAW_27:
            self.player_hand_rank = evaluate_27_lowball(self.player_hand)
            self.cpu_hand_rank = evaluate_27_lowball(self.cpu_hand)
            self.player_details = get_hand_details(self.player_hand, self.variant)
            self.cpu_details = get_hand_details(self.cpu_hand, self.variant)

            pot = self.player_bet + self.cpu_bet
            p_desc = self.player_details.splitlines()[-1]
            c_desc = self.cpu_details.splitlines()[-1]
            self.comparison_text = f"Your Low: {p_desc}  |  CPU Low: {c_desc}  |  "

            if self.player_hand_rank < self.cpu_hand_rank:
                self.result_message = f"YOU WIN LOWBALL! +{pot} chips"
                self.player_chips += pot
                self.comparison_text += "Winner: YOU (lower 2-7 hand)"
                self._record_outcome("win")
            elif self.cpu_hand_rank < self.player_hand_rank:
                self.result_message = f"CPU WINS LOWBALL! -{self.player_bet} chips"
                self.cpu_chips += pot
                self.comparison_text += "Winner: CPU (lower 2-7 hand)"
                self._record_outcome("loss")
            else:
                self.result_message = "TIE! Split Pot"
                self.player_chips += self.player_bet
                self.cpu_chips += self.cpu_bet
                self.comparison_text += "Result: Exact lowball tie"
                self._record_outcome("push")
            return

        if self.variant == GameVariant.HOLDEM:
            self.player_hand_rank, p_best = evaluate_best_holdem(self.player_hand, self.community_cards)
            self.cpu_hand_rank, c_best = evaluate_best_holdem(self.cpu_hand, self.community_cards)
            self.player_details = (
                f"Hole: {format_cards(self.player_hand)}\n"
                f"Best 5: {format_cards(p_best)}"
            )
            self.cpu_details = (
                f"Hole: {format_cards(self.cpu_hand)}\n"
                f"Best 5: {format_cards(c_best)}"
            )
        elif self.variant == GameVariant.THREE_CARD:
            self.player_hand_rank = evaluate_three_card_hand(self.player_hand)
            self.cpu_hand_rank = evaluate_three_card_hand(self.cpu_hand)
            self.player_details = get_hand_details(self.player_hand, self.variant)
            self.cpu_details = get_hand_details(self.cpu_hand, self.variant)

            p_name = get_three_card_hand_name(self.player_hand_rank[0])
            c_name = get_three_card_hand_name(self.cpu_hand_rank[0])
            ante = self.player_bet // 2
            play = self.player_bet - ante
            dealer_qualifies = self.cpu_hand_rank >= (0, [12])

            self.comparison_text = f"Your 3-Card: {p_name}  |  Dealer: {c_name}  |  "
            if not dealer_qualifies:
                win = ante * 2 + play
                self.player_chips += win
                self.result_message = f"DEALER NO QUALIFY! +{ante} chip"
                self.comparison_text += "Dealer < Queen-high: Ante pays 1:1, Play pushes."
                self._record_outcome("win")
            elif self.player_hand_rank > self.cpu_hand_rank:
                win = self.player_bet * 2
                self.player_chips += win
                self.result_message = f"YOU BEAT DEALER! +{self.player_bet} chips"
                self.comparison_text += f"Winner: YOU ({p_name} beats {c_name})"
                self._record_outcome("win")
            elif self.cpu_hand_rank > self.player_hand_rank:
                self.result_message = f"DEALER WINS! -{self.player_bet} chips"
                self.comparison_text += f"Winner: DEALER ({c_name} beats {p_name})"
                self._record_outcome("loss")
            else:
                self.player_chips += self.player_bet
                self.result_message = "TIE! Push"
                self.comparison_text += "Result: Push"
                self._record_outcome("push")
            return
        else:
            self.player_hand_rank = evaluate_hand(self.player_hand)
            self.cpu_hand_rank = evaluate_hand(self.cpu_hand)
            self.player_details = get_hand_details(self.player_hand, self.variant)
            self.cpu_details = get_hand_details(self.cpu_hand, self.variant)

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
            self._record_outcome("win")
        elif self.cpu_hand_rank > self.player_hand_rank:
            self.result_message = f"YOU LOSE! -{self.player_bet} chips"
            self.cpu_chips += pot
            self.comparison_text += f"Winner: CPU ({cpu_name} beats {player_name})"
            self._record_outcome("loss")
        else:
            self.result_message = "TIE! Push"
            self.player_chips += self.player_bet
            self.cpu_chips += self.cpu_bet
            self.comparison_text += "Result: TIE (same hand rank)"
            self._record_outcome("push")

    def draw(self):
        screen.fill(BLACK)
        pygame.draw.rect(screen, GREEN, (0, 0, SCREEN_WIDTH, 78))
        pygame.draw.line(screen, OUTLINE, (0, 77), (SCREEN_WIDTH, 77), 1)

        brand = font_medium.render(self.variant.value, True, WHITE)
        subtitle = font_tiny.render("CARD & POKER SUITE", True, LIGHT_GRAY)
        screen.blit(brand, (26, 13))
        screen.blit(subtitle, (28, 44))

        screen.blit(font_tiny.render("GAME VARIANT", True, LIGHT_GRAY), (344, 9))
        for var, btn in self.variant_buttons.items():
            btn.active = self.variant == var
            btn.draw(screen)

        self._draw_stat_card(836, 14, 134, "YOUR CHIPS", self.player_chips, MINT)
        if self.variant == GameVariant.VIDEO_POKER:
            self._draw_stat_card(980, 14, 134, "WAGER", self.player_bet, YELLOW)
        elif self.variant == GameVariant.BLACKJACK:
            self._draw_stat_card(980, 14, 134, "BET", self.current_bet, YELLOW)
        else:
            self._draw_stat_card(980, 14, 134, "CPU CHIPS", self.cpu_chips, WHITE)
            self._draw_stat_card(1124, 14, 134, "POT", self.player_bet + self.cpu_bet, YELLOW)

        if self.variant in (GameVariant.FIVE_DRAW, GameVariant.TRIPLE_DRAW_27):
            screen.blit(font_tiny.render("CPU SKILL", True, LIGHT_GRAY), (1330, 9))
            self.easy_button.draw(screen)
            self.hard_button.draw(screen)

        table_rect = pygame.Rect(24, 92, 738, 566)
        pygame.draw.rect(screen, SURFACE, table_rect, border_radius=20)
        pygame.draw.rect(screen, OUTLINE, table_rect, 1, border_radius=20)

        phase_label = self._get_phase_banner()
        self._draw_pill(screen, 48, 108, phase_label, YELLOW)

        # Compact session record pill on top-right of table
        st = self.session_stats[self.variant]
        rec_txt = f"SESSION  {st['wins']}W / {st['hands']}H  (STREAK {st['streak']})"
        screen.blit(font_tiny.render(rec_txt, True, LIGHT_GRAY), (510, 114))

        if self.variant != GameVariant.VIDEO_POKER:
            opp_title = "DEALER" if self.variant in (GameVariant.THREE_CARD, GameVariant.BLACKJACK) else "OPPONENT"
            screen.blit(font_tiny.render(opp_title, True, LIGHT_GRAY), (60, 140))
            for i, card in enumerate(self.cpu_hand):
                x = CPU_CARD_X + i * (CARD_WIDTH + CARD_GAP)
                y = CPU_CARD_Y
                if self.phase == "SHOWDOWN":
                    facedown = False
                elif self.variant == GameVariant.FIVE_STUD:
                    facedown = i == 0
                elif self.variant == GameVariant.BLACKJACK:
                    facedown = i == 1
                else:
                    facedown = True
                card.draw(screen, x, y, facedown=facedown)

        if self.variant == GameVariant.HOLDEM:
            screen.blit(font_tiny.render("COMMUNITY BOARD", True, YELLOW), (60, 280))
            for i in range(5):
                x = BOARD_CARD_X + i * (CARD_WIDTH + CARD_GAP)
                y = BOARD_CARD_Y
                if i < len(self.community_cards):
                    self.community_cards[i].draw(screen, x, y, facedown=False)
                else:
                    slot = pygame.Rect(x, y, CARD_WIDTH, CARD_HEIGHT)
                    pygame.draw.rect(screen, SURFACE_LIGHT, slot, border_radius=10)
                    pygame.draw.rect(screen, OUTLINE, slot, 1, border_radius=10)
        else:
            pygame.draw.line(screen, OUTLINE, (52, 342), (734, 342), 1)
            bet_text = font_tiny.render(f"CURRENT BET  {self.current_bet} CHIPS", True, YELLOW)
            screen.blit(bet_text, (60, 360))

        # Player Hand Row (plus optional Split Hand on right side of row)
        hand_label = "YOUR HAND (SPLIT 1)" if self.split_hand is not None else "YOUR HAND"
        screen.blit(font_tiny.render(hand_label, True, MINT if self.active_bj_hand == 0 and self.split_hand is not None else LIGHT_GRAY), (60, 415))
        for i, card in enumerate(self.player_hand):
            x = PLAYER_CARD_X + i * (CARD_WIDTH + CARD_GAP)
            y = PLAYER_CARD_Y
            selected = i in self.player_selected
            hovered = self.hovered_card_idx == i
            badge = None
            if self.variant == GameVariant.VIDEO_POKER and self.phase == "DRAWING" and selected:
                badge = "HOLD"
            elif self.variant == GameVariant.FIVE_STUD and i == 0 and self.phase != "SHOWDOWN":
                badge = "HOLE"
            card.draw(screen, x, y, selected=selected, hovered=hovered, facedown=False, badge_text=badge)

        if self.split_hand is not None:
            split_x_base = 435
            split_lbl_color = MINT if self.active_bj_hand == 1 else LIGHT_GRAY
            screen.blit(font_tiny.render("SPLIT HAND 2", True, split_lbl_color), (split_x_base, 415))
            for i, card in enumerate(self.split_hand):
                x = split_x_base + i * 52
                card.draw(screen, x, PLAYER_CARD_Y, facedown=False)

        if self.phase == "DRAWING":
            sel_txt = (
                f"{len(self.player_selected)}/5 held"
                if self.variant == GameVariant.VIDEO_POKER
                else f"{len(self.player_selected)}/{MAX_DISCARDS} selected"
            )
            screen.blit(font_tiny.render(sel_txt, True, YELLOW), (615, 415))

        self._configure_action_buttons()
        self.deal_button.draw(screen)
        if self.phase == "BETTING":
            self.bet_1_button.draw(screen)
            self.bet_5_button.draw(screen)
            if self.variant != GameVariant.VIDEO_POKER:
                self.check_button.draw(screen)
            hint = self.status_hint or self._default_betting_hint()
            hint_color = RED if any(w in hint for w in ("Not enough", "Need", "first")) else LIGHT_GRAY
            screen.blit(font_tiny.render(hint, True, hint_color), (578, 696))
        elif self.phase == "PLAYER_TURN" and self.variant == GameVariant.BLACKJACK:
            self.draw_button.draw(screen)
            if self._can_blackjack_double():
                self.bet_1_button.draw(screen)
            if self._can_blackjack_split():
                self.bet_5_button.draw(screen)
            self.check_button.draw(screen)
            hint = self.status_hint or "HIT, STAND, or DOUBLE"
            screen.blit(font_tiny.render(hint, True, LIGHT_GRAY), (578, 696))
        elif self.phase == "DRAWING":
            self.draw_button.draw(screen)
            default_draw_hint = (
                "Click cards [1-5] to HOLD, Space/DRAW to deal"
                if self.variant == GameVariant.VIDEO_POKER
                else f"Select up to {MAX_DISCARDS} cards [1-5], Space/DRAW to draw"
            )
            hint = self.status_hint or default_draw_hint
            hint_color = YELLOW if self.status_hint else LIGHT_GRAY
            screen.blit(font_tiny.render(hint, True, hint_color), (578, 696))

        if self.phase == "SHOWDOWN" and self.result_message:
            result_text = font_medium.render(self.result_message, True, self._result_color())
            result_rect = result_text.get_rect(center=(393, 608))
            screen.blit(result_text, result_rect)

        self._draw_analysis_panel()
        pygame.display.flip()

    def _get_phase_banner(self):
        if self.phase == "SHOWDOWN":
            return "HAND REVEAL"
        if self.phase == "PLAYER_TURN" and self.variant == GameVariant.BLACKJACK:
            return "YOUR TURN  —  HIT OR STAND"
        if self.phase == "DRAWING":
            if self.variant == GameVariant.VIDEO_POKER:
                return "CHOOSE CARDS TO HOLD"
            if self.variant == GameVariant.TRIPLE_DRAW_27:
                return f"DRAW ROUND {self.draw_round} OF {self.max_draw_rounds}"
            return "SELECT CARDS TO DISCARD"
        if self.variant == GameVariant.THREE_CARD and self.player_bet > 0:
            return "PLAY OR FOLD"
        if self.variant == GameVariant.FIVE_STUD:
            return f"STREET {len(self.player_hand) - 1} OF 4  —  PLACE BET"
        if self.variant == GameVariant.HOLDEM:
            street_map = {0: "PRE-FLOP", 3: "FLOP", 4: "TURN", 5: "RIVER"}
            return f"{street_map.get(len(self.community_cards), 'BETTING')}  —  PLACE BET"
        return "PLACE YOUR BET"

    def _default_betting_hint(self):
        if self.variant == GameVariant.BLACKJACK:
            return "Bet 1 or 5 chips to deal cards"
        if self.variant == GameVariant.VIDEO_POKER:
            return "Bet 1 or 5 chips to deal draw"
        if self.variant == GameVariant.THREE_CARD:
            return "Post Ante (BET 1 / BET 5) to see Play option"
        return "Choose a wager or CHECK to continue"

    def _configure_action_buttons(self):
        if self.variant == GameVariant.BLACKJACK and self.phase == "PLAYER_TURN":
            self.draw_button.text = "HIT"
            active_wager = self.split_bet if self.active_bj_hand == 1 and self.split_hand is not None else self.player_bet
            self.bet_1_button.text = f"DBL {active_wager}"
            self.bet_5_button.text = f"SPLIT {self.player_bet}"
            self.check_button.text = "STAND"
            return

        if self.variant == GameVariant.THREE_CARD and self.phase == "BETTING" and self.player_bet > 0:
            ante = self.player_bet
            self.bet_1_button.text = f"PLAY {ante}"
            self.bet_5_button.text = "—"
            self.check_button.text = "FOLD"
        else:
            self.bet_1_button.text = "BET 1"
            self.bet_5_button.text = "BET 5"
            self.check_button.text = "CHECK"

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
        screen.blit(font_tiny.render(f"MODE: {self.variant.value}", True, LIGHT_GRAY), (814, 143))
        pygame.draw.line(screen, OUTLINE, (814, 169), (1468, 169), 1)

        if self.phase == "SHOWDOWN":
            if self.variant == GameVariant.VIDEO_POKER:
                hand_label, _ = get_video_poker_payout(self.player_hand)
                self._draw_hand_summary(814, 188, 654, "FINAL VIDEO POKER HAND", hand_label, self.player_details, MINT)
            elif self.variant == GameVariant.BLACKJACK:
                p_lbl = (
                    f"{format_blackjack_total(self.player_hand, natural_allowed=not self.was_split)} / "
                    f"{format_blackjack_total(self.split_hand, natural_allowed=False)}"
                    if self.split_hand is not None
                    else format_blackjack_total(self.player_hand, natural_allowed=not self.was_split)
                )
                self._draw_hand_summary(814, 188, 318, "YOUR TOTAL", p_lbl, self.player_details, MINT)
                self._draw_hand_summary(
                    1145, 188, 323, "DEALER TOTAL",
                    format_blackjack_total(self.cpu_hand), self.cpu_details, RED,
                )
            else:
                p_name = self._current_player_rank_label()
                c_name = self._current_cpu_rank_label()
                opp_heading = "DEALER" if self.variant == GameVariant.THREE_CARD else "OPPONENT"
                self._draw_hand_summary(814, 188, 318, "YOUR HAND", p_name, self.player_details, MINT)
                self._draw_hand_summary(1145, 188, 323, opp_heading, c_name, self.cpu_details, RED)

            comparison_rect = pygame.Rect(814, 372, 654, 254)
            pygame.draw.rect(screen, SURFACE_LIGHT, comparison_rect, border_radius=14)
            pygame.draw.rect(screen, OUTLINE, comparison_rect, 1, border_radius=14)
            screen.blit(font_tiny.render("ROUND RESULT", True, YELLOW), (834, 390))
            self._draw_wrapped(self.comparison_text, 834, 421, 610, WHITE, font_small, 8)
            self._draw_wrapped(self.result_message, 834, 546, 610, self._result_color(), font_medium, 5)
            return

        live_title, live_details = self._get_live_player_summary()
        self._draw_hand_summary(814, 188, 654, "YOUR CURRENT HAND", live_title, live_details, MINT)

        pygame.draw.line(screen, OUTLINE, (814, 374), (1468, 374), 1)
        self._draw_reference_table()

    def _current_player_rank_label(self):
        if self.variant == GameVariant.THREE_CARD:
            return get_three_card_hand_name(self.player_hand_rank[0])
        if self.variant == GameVariant.TRIPLE_DRAW_27:
            return self.player_details.splitlines()[-1]
        return get_hand_name(self.player_hand_rank[0])

    def _current_cpu_rank_label(self):
        if self.variant == GameVariant.THREE_CARD:
            return get_three_card_hand_name(self.cpu_hand_rank[0])
        if self.variant == GameVariant.TRIPLE_DRAW_27:
            return self.cpu_details.splitlines()[-1]
        return get_hand_name(self.cpu_hand_rank[0])

    def _get_live_player_summary(self):
        if self.variant == GameVariant.BLACKJACK:
            target = (
                self.split_hand
                if self.active_bj_hand == 1 and self.split_hand is not None
                else self.player_hand
            )
            details = get_hand_details(self.player_hand, self.variant, natural_allowed=not self.was_split)
            if self.split_hand is not None:
                details += "\n" + get_hand_details(self.split_hand, self.variant, natural_allowed=False).replace("Cards:", "Split:")
            return format_blackjack_total(target, natural_allowed=not self.was_split), details
        if self.variant == GameVariant.VIDEO_POKER:
            label, _ = get_video_poker_payout(self.player_hand)
            return label, get_hand_details(self.player_hand, self.variant)
        if self.variant == GameVariant.TRIPLE_DRAW_27:
            details = get_hand_details(self.player_hand, self.variant)
            return details.splitlines()[-1], details
        if self.variant == GameVariant.THREE_CARD:
            score = evaluate_three_card_hand(self.player_hand)
            return get_three_card_hand_name(score[0]), get_hand_details(self.player_hand, self.variant)
        if self.variant == GameVariant.HOLDEM:
            score, best_five = evaluate_best_holdem(self.player_hand, self.community_cards)
            label = get_hand_name(score[0]) if len(best_five) == 5 else "Hole Cards"
            details = (
                f"Hole: {format_cards(self.player_hand)}\n"
                f"Board: {format_cards(self.community_cards) or 'Waiting for Flop'}"
            )
            return label, details
        if self.variant == GameVariant.FIVE_STUD:
            if len(self.player_hand) == 5:
                score = evaluate_hand(self.player_hand)
                return get_hand_name(score[0]), get_hand_details(self.player_hand, self.variant)
            return f"{len(self.player_hand)}-Card Stud Hand", get_hand_details(self.player_hand, self.variant)

        current_rank = evaluate_hand(self.player_hand)
        return get_hand_name(current_rank[0]), get_hand_details(self.player_hand, self.variant)

    def _draw_reference_table(self):
        if self.variant == GameVariant.BLACKJACK:
            screen.blit(font_tiny.render("BLACKJACK (21) RULES & KEYS", True, YELLOW), (814, 394))
            notes = [
                "1. Closest to 21 without going over wins; J/Q/K = 10, A = 1 or 11.",
                "2. Natural 21 on initial two cards pays 3:2; Dealer stands on 17+.",
                "3. DOUBLE (2-card hand) doubles bet for 1 card; SPLIT pairs into 2 hands.",
                "4. Keys: [B] Bet 1, [V] Bet 5, [H] Hit, [S] Stand, [Space] Deal next hand.",
            ]
            for idx, line in enumerate(notes):
                screen.blit(font_small.render(line, True, WHITE), (814, 430 + idx * 36))
            return

        if self.variant == GameVariant.VIDEO_POKER:
            screen.blit(font_tiny.render("JACKS OR BETTER PAYTABLE (MULTIPLIER)", True, YELLOW), (814, 394))
            for idx, (name, mult) in enumerate(VIDEO_POKER_PAYTABLE):
                col = idx // 5
                row = idx % 5
                x = 814 + col * 330
                y = 428 + row * 38
                badge = pygame.Rect(x, y, 46, 26)
                pygame.draw.rect(screen, SURFACE_LIGHT, badge, border_radius=7)
                screen.blit(font_tiny.render(f"{mult}x", True, YELLOW if idx == 0 else MINT), (x + 10, y + 6))
                screen.blit(font_small.render(name, True, WHITE), (x + 56, y + 4))
            return

        if self.variant == GameVariant.THREE_CARD:
            screen.blit(font_tiny.render("3-CARD POKER RANKINGS & DEALER RULE", True, YELLOW), (814, 394))
            screen.blit(
                font_tiny.render("Dealer must hold Queen-High or better to qualify.", True, LIGHT_GRAY),
                (814, 418),
            )
            for idx, (name, mult) in enumerate(THREE_CARD_PAIR_PLUS):
                y = 450 + idx * 36
                badge = pygame.Rect(814, y, 46, 26)
                pygame.draw.rect(screen, SURFACE_LIGHT, badge, border_radius=7)
                screen.blit(font_tiny.render(f"{mult}:1", True, MINT), (824, y + 6))
                screen.blit(font_small.render(name, True, WHITE), (870, y + 4))
            return

        if self.variant == GameVariant.TRIPLE_DRAW_27:
            screen.blit(font_tiny.render("2-7 TRIPLE DRAW LOWBALL RULES", True, YELLOW), (814, 394))
            notes = [
                "1. Lowest 5-card hand wins; Aces are ALWAYS high (14).",
                "2. Straights and flushes count AGAINST your hand.",
                "3. Best possible hand (The Wheel): 7-5-4-3-2 unsuited.",
                "4. Up to 3 betting & drawing rounds per hand.",
            ]
            for idx, line in enumerate(notes):
                screen.blit(font_small.render(line, True, WHITE), (814, 430 + idx * 36))
            return

        screen.blit(font_tiny.render("POKER HAND RANKINGS", True, YELLOW), (814, 394))
        rankings = [
            "Straight Flush", "Four of a Kind", "Full House",
            "Flush", "Straight", "Three of a Kind",
            "Two Pair", "One Pair", "High Card",
        ]
        for index, name in enumerate(rankings):
            column = index // 5
            row = index % 5
            x = 814 + column * 320
            y = 428 + row * 38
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
            game.update_card_hover(mouse_pos)
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5):
                game.player_select_card(event.key - pygame.K_1)
            elif event.key == pygame.K_b and game.phase == "BETTING":
                game.player_bet_chips(1)
            elif event.key == pygame.K_v and game.phase == "BETTING":
                game.player_bet_chips(5)
            elif event.key == pygame.K_h and game.phase == "PLAYER_TURN" and game.variant == GameVariant.BLACKJACK:
                game.player_draw()
            elif event.key == pygame.K_s and game.phase == "PLAYER_TURN" and game.variant == GameVariant.BLACKJACK:
                game.player_check()
            elif event.key in (pygame.K_SPACE, pygame.K_RETURN):
                if game.phase == "DRAWING":
                    game.player_draw()
                elif game.phase == "SHOWDOWN":
                    game.deal_new_game()
            elif event.key == pygame.K_n:
                game.deal_new_game()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            clicked_variant = None
            for var, btn in game.variant_buttons.items():
                if btn.is_clicked(mouse_pos):
                    clicked_variant = var
                    break
            if clicked_variant is not None:
                game.set_variant(clicked_variant)
            elif game.easy_button.is_clicked(mouse_pos):
                game.toggle_difficulty(Difficulty.EASY)
            elif game.hard_button.is_clicked(mouse_pos):
                game.toggle_difficulty(Difficulty.HARD)
            elif game.deal_button.is_clicked(mouse_pos):
                game.deal_new_game()
            elif game.phase == "PLAYER_TURN" and game.variant == GameVariant.BLACKJACK:
                if game.draw_button.is_clicked(mouse_pos):
                    game.player_draw()  # HIT
                elif game.bet_1_button.is_clicked(mouse_pos) and game._can_blackjack_double():
                    game.player_bet_chips(game.player_bet)  # DOUBLE
                elif game.bet_5_button.is_clicked(mouse_pos) and game._can_blackjack_split():
                    game.blackjack_split()  # SPLIT
                elif game.check_button.is_clicked(mouse_pos):
                    game.player_check()  # STAND
            elif game.phase == "BETTING":
                if game.variant == GameVariant.THREE_CARD and game.player_bet > 0:
                    if game.bet_1_button.is_clicked(mouse_pos):
                        game.player_bet_chips(game.player_bet)
                    elif game.check_button.is_clicked(mouse_pos):
                        game.player_check()
                else:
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
                    for i in range(len(game.player_hand)):
                        card_x = PLAYER_CARD_X + i * (CARD_WIDTH + CARD_GAP)
                        card_y = PLAYER_CARD_Y - 12
                        card_rect = pygame.Rect(card_x, card_y, CARD_WIDTH, CARD_HEIGHT + 12)
                        if card_rect.collidepoint(mouse_pos):
                            game.player_select_card(i)

    for btn in game.variant_buttons.values():
        btn.check_hover(mouse_pos)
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
