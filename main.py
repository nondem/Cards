import pygame
import os
import random
from pathlib import Path
from enum import Enum
from collections import Counter

# Initialize pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720

# Colors
GREEN = (34, 139, 34)  # Forest green (card table color)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (100, 100, 100)
LIGHT_GRAY = (150, 150, 150)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 100, 255)

# Setup display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("5-Card Draw Poker")
clock = pygame.time.Clock()
font_large = pygame.font.Font(None, 48)
font_medium = pygame.font.Font(None, 32)
font_small = pygame.font.Font(None, 24)

# Difficulty Enum
class Difficulty(Enum):
    EASY = 1
    HARD = 2

# Card class
class Card:
    def __init__(self, filename):
        asset_path = Path("assets") / filename
        self.filename = filename
        self.image = pygame.image.load(str(asset_path))
        self.rect = self.image.get_rect()
        # Extract rank and suit from filename (e.g., "2_of_hearts.png")
        self.rank, self.suit = self._parse_filename(filename)
        self.rank_value = self._get_rank_value()
    
    def _parse_filename(self, filename):
        # Parse "2_of_hearts.png" -> rank="2", suit="H"
        name = filename.replace('.png', '').lower()
        suit_map = {'hearts': 'H', 'diamonds': 'D', 'clubs': 'C', 'spades': 'S'}
        
        if 'of' in name:
            parts = name.split('_of_')
            rank = parts[0]
            suit_name = parts[1]
            suit = suit_map.get(suit_name, 'S')
            
            # Normalize rank names
            rank_map = {'ace': 'A', 'jack': 'J', 'queen': 'Q', 'king': 'K'}
            rank = rank_map.get(rank, rank)
            return rank, suit
        return '2', 'H'
    
    def _get_rank_value(self):
        rank_map = {'2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, 
                    '9': 9, '10': 10, 'J': 11, 'Q': 12, 'K': 13, 'A': 14}
        return rank_map.get(self.rank, 0)
    
    def draw(self, surface, x, y, selected=False, facedown=False):
        if facedown:
            # Draw card back (red rectangle)
            rect = pygame.Rect(x, y, 80, 120)
            pygame.draw.rect(surface, RED, rect)
            pygame.draw.rect(surface, WHITE, rect, 2)
        else:
            rect = self.image.get_rect(topleft=(x, y))
            surface.blit(self.image, rect)
            
            # Draw selection indicator
            if selected:
                pygame.draw.rect(surface, YELLOW, rect, 4)

# Deck class
class Deck:
    def __init__(self):
        self.cards = []
        self._create_deck()
    
    def _create_deck(self):
        # Use actual card filenames from assets folder
        card_filenames = [
            '2_of_hearts.png', '2_of_diamonds.png', '2_of_clubs.png', '2_of_spades.png',
            '3_of_hearts.png', '3_of_diamonds.png', '3_of_clubs.png', '3_of_spades.png',
            '4_of_hearts.png', '4_of_diamonds.png', '4_of_clubs.png', '4_of_spades.png',
            '5_of_hearts.png', '5_of_diamonds.png', '5_of_clubs.png', '5_of_spades.png',
            '6_of_hearts.png', '6_of_diamonds.png', '6_of_clubs.png', '6_of_spades.png',
            '7_of_hearts.png', '7_of_diamonds.png', '7_of_clubs.png', '7_of_spades.png',
            '8_of_hearts.png', '8_of_diamonds.png', '8_of_clubs.png', '8_of_spades.png',
            '9_of_hearts.png', '9_of_diamonds.png', '9_of_clubs.png', '9_of_spades.png',
            '10_of_hearts.png', '10_of_diamonds.png', '10_of_clubs.png', '10_of_spades.png',
            'jack_of_hearts.png', 'jack_of_diamonds.png', 'jack_of_clubs.png', 'jack_of_spades.png',
            'queen_of_hearts.png', 'queen_of_diamonds.png', 'queen_of_clubs.png', 'queen_of_spades.png',
            'king_of_hearts.png', 'king_of_diamonds.png', 'king_of_clubs.png', 'king_of_spades.png',
            'ace_of_hearts.png', 'ace_of_diamonds.png', 'ace_of_clubs.png', 'ace_of_spades.png'
        ]
        
        for filename in card_filenames:
            asset_path = Path("assets") / filename
            if asset_path.exists():
                self.cards.append(Card(filename))
    
    def shuffle(self):
        random.shuffle(self.cards)
    
    def deal(self, num_cards):
        dealt = []
        for _ in range(num_cards):
            if self.cards:
                dealt.append(self.cards.pop())
        return dealt

# Hand evaluation function
def evaluate_hand(cards):
    """
    Evaluates a poker hand and returns a tuple (rank, tie_breaker)
    Rank: 0=High Card, 1=Pair, 2=Two Pair, 3=Three of a Kind, 
           4=Straight, 5=Flush, 6=Full House, 7=Four of a Kind, 8=Straight Flush
    """
    if len(cards) != 5:
        return (0, [])
    
    ranks = [c.rank_value for c in cards]
    suits = [c.suit for c in cards]
    
    # Check flush
    is_flush = len(set(suits)) == 1
    
    # Check straight
    sorted_ranks = sorted(ranks)
    is_straight = (sorted_ranks[-1] - sorted_ranks[0] == 4 and 
                   len(set(sorted_ranks)) == 5)
    # Ace-low straight (A,2,3,4,5)
    is_ace_low_straight = sorted_ranks == [2, 3, 4, 5, 14]
    is_straight = is_straight or is_ace_low_straight
    
    # Count ranks
    rank_counts = Counter(ranks)
    counts = sorted(rank_counts.values(), reverse=True)
    
    # Determine hand rank
    if is_straight and is_flush:
        return (8, sorted(ranks, reverse=True))
    elif counts == [4, 1]:
        return (7, sorted(ranks, reverse=True))
    elif counts == [3, 2]:
        return (6, sorted(ranks, reverse=True))
    elif is_flush:
        return (5, sorted(ranks, reverse=True))
    elif is_straight:
        return (4, sorted(ranks, reverse=True))
    elif counts == [3, 1, 1]:
        return (3, sorted(ranks, reverse=True))
    elif counts == [2, 2, 1]:
        return (2, sorted(ranks, reverse=True))
    elif counts == [2, 1, 1, 1]:
        return (1, sorted(ranks, reverse=True))
    else:
        return (0, sorted(ranks, reverse=True))

# Button class
class Button:
    def __init__(self, x, y, width, height, text, color=GRAY):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hovered = False
    
    def draw(self, surface):
        color = LIGHT_GRAY if self.hovered else self.color
        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, WHITE, self.rect, 2)
        
        text_surf = font_small.render(self.text, True, BLACK)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
    
    def check_hover(self, pos):
        self.hovered = self.rect.collidepoint(pos)
    
    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

# Game class
class PokerGame:
    def __init__(self):
        self.difficulty = Difficulty.EASY
        self.phase = "DEAL"  # DEAL, DRAWING, SHOWDOWN
        self.deck = Deck()
        self.player_hand = []
        self.cpu_hand = []
        self.player_selected = set()  # Indices of selected cards
        self.result_message = ""
        self.message_timer = 0
        
        # UI Buttons
        self.deal_button = Button(100, 650, 100, 50, "DEAL", BLUE)
        self.draw_button = Button(220, 650, 100, 50, "DRAW", BLUE)
        self.easy_button = Button(1000, 50, 120, 40, "EASY", GRAY)
        self.hard_button = Button(1130, 50, 120, 40, "HARD", GRAY)
        
        self.deal_new_game()
    
    def deal_new_game(self):
        self.deck = Deck()
        self.deck.shuffle()
        self.player_hand = self.deck.deal(5)
        self.cpu_hand = self.deck.deal(5)
        self.player_selected = set()
        self.phase = "DRAWING"
        self.result_message = ""
        self.message_timer = 0
    
    def toggle_difficulty(self, new_difficulty):
        self.difficulty = new_difficulty
    
    def player_select_card(self, card_index):
        if card_index in self.player_selected:
            self.player_selected.remove(card_index)
        else:
            self.player_selected.add(card_index)
    
    def player_draw(self):
        if self.phase != "DRAWING":
            return
        
        # Replace selected cards
        for idx in sorted(self.player_selected, reverse=True):
            if self.deck.cards:
                self.player_hand[idx] = self.deck.cards.pop()
        
        self.player_selected = set()
        
        # CPU draws
        self.cpu_draw()
        
        # Evaluate and show result
        self.showdown()
    
    def cpu_draw(self):
        if self.difficulty == Difficulty.EASY:
            # Easy: discard 0-3 random cards
            num_to_discard = random.randint(0, 3)
            indices_to_discard = random.sample(range(5), num_to_discard)
        else:  # HARD
            # Hard: keep pairs/trips, discard kickers
            indices_to_discard = self._cpu_smart_draw()
        
        # Replace selected cards
        for idx in sorted(indices_to_discard, reverse=True):
            if self.deck.cards:
                self.cpu_hand[idx] = self.deck.cards.pop()
    
    def _cpu_smart_draw(self):
        """CPU keeps pairs/trips, discards kickers"""
        rank_counts = Counter([c.rank_value for c in self.cpu_hand])
        
        discard_indices = []
        for i, card in enumerate(self.cpu_hand):
            # Keep if it's part of a pair or better
            if rank_counts[card.rank_value] >= 2:
                continue
            discard_indices.append(i)
        
        # If no pairs, discard up to 3 worst cards
        if len(discard_indices) == 5:
            sorted_by_value = sorted(range(5), key=lambda i: self.cpu_hand[i].rank_value)
            discard_indices = sorted_by_value[:3]
        
        return discard_indices[:3]  # Max 3 discards
    
    def showdown(self):
        self.phase = "SHOWDOWN"
        
        player_rank = evaluate_hand(self.player_hand)
        cpu_rank = evaluate_hand(self.cpu_hand)
        
        if player_rank > cpu_rank:
            self.result_message = "YOU WIN!"
        elif cpu_rank > player_rank:
            self.result_message = "YOU LOSE!"
        else:
            self.result_message = "TIE!"
        
        self.message_timer = 300  # Display for 5 seconds at 60 FPS
    
    def draw(self):
        screen.fill(GREEN)
        
        # Draw difficulty buttons
        self.easy_button.draw(screen)
        self.hard_button.draw(screen)
        
        difficulty_text = font_small.render(f"Difficulty: {self.difficulty.name}", True, WHITE)
        screen.blit(difficulty_text, (900, 10))
        
        # Draw CPU hand (face down)
        cpu_label = font_medium.render("CPU HAND", True, WHITE)
        screen.blit(cpu_label, (50, 20))
        for i, card in enumerate(self.cpu_hand):
            x = 50 + i * 100
            y = 60
            is_revealed = self.phase == "SHOWDOWN"
            card.draw(screen, x, y, facedown=not is_revealed)
        
        # Draw player hand
        player_label = font_medium.render("YOUR HAND", True, WHITE)
        screen.blit(player_label, (50, 400))
        for i, card in enumerate(self.player_hand):
            x = 50 + i * 100
            y = 440
            selected = i in self.player_selected
            card.draw(screen, x, y, selected=selected, facedown=False)
        
        # Draw buttons
        self.deal_button.draw(screen)
        self.draw_button.draw(screen)
        
        # Draw phase info
        if self.phase == "DRAWING":
            info_text = font_small.render("Click cards to select, then DRAW to exchange", True, WHITE)
            screen.blit(info_text, (350, 660))
        elif self.phase == "SHOWDOWN" and self.result_message:
            result_color = (0, 255, 0) if "WIN" in self.result_message else (255, 0, 0) if "LOSE" in self.result_message else YELLOW
            result_text = font_large.render(self.result_message, True, result_color)
            result_rect = result_text.get_rect(center=(640, 350))
            screen.blit(result_text, result_rect)
        
        pygame.display.flip()
    
    def update(self):
        if self.message_timer > 0:
            self.message_timer -= 1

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
            # Check difficulty buttons
            if game.easy_button.is_clicked(mouse_pos):
                game.toggle_difficulty(Difficulty.EASY)
            elif game.hard_button.is_clicked(mouse_pos):
                game.toggle_difficulty(Difficulty.HARD)
            # Check game buttons
            elif game.deal_button.is_clicked(mouse_pos):
                game.deal_new_game()
            elif game.draw_button.is_clicked(mouse_pos) and game.phase == "DRAWING":
                game.player_draw()
            # Check card clicks
            elif game.phase == "DRAWING":
                for i in range(5):
                    card_x = 50 + i * 100
                    card_y = 440
                    card_rect = pygame.Rect(card_x, card_y, 80, 120)
                    if card_rect.collidepoint(mouse_pos):
                        game.player_select_card(i)
    
    # Update button hover states
    game.easy_button.check_hover(mouse_pos)
    game.hard_button.check_hover(mouse_pos)
    game.deal_button.check_hover(mouse_pos)
    game.draw_button.check_hover(mouse_pos)
    
    game.update()
    game.draw()
    clock.tick(60)

pygame.quit()
