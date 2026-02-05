import pygame
import os
import random
from pathlib import Path
from enum import Enum
from collections import Counter

# Initialize pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 1600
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
        # Scale down image to 60x90
        scaled_image = pygame.transform.scale(self.image, (60, 90))
        if facedown:
            # Draw card back (red rectangle)
            rect = pygame.Rect(x, y, 60, 90)
            pygame.draw.rect(surface, RED, rect)
            pygame.draw.rect(surface, WHITE, rect, 2)
        else:
            rect = scaled_image.get_rect(topleft=(x, y))
            surface.blit(scaled_image, rect)
            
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

def get_hand_name(rank):
    """Convert hand rank number to readable name"""
    names = {
        0: "High Card",
        1: "One Pair",
        2: "Two Pair",
        3: "Three of a Kind",
        4: "Straight",
        5: "Flush",
        6: "Full House",
        7: "Four of a Kind",
        8: "Straight Flush"
    }
    return names.get(rank, "Unknown")

def get_hand_details(cards):
    """Get detailed analysis of a hand"""
    if len(cards) != 5:
        return "Invalid hand"
    
    ranks = [c.rank_value for c in cards]
    suits = [c.suit for c in cards]
    rank_counts = Counter(ranks)
    
    # Get rank names
    rank_names = {2: '2', 3: '3', 4: '4', 5: '5', 6: '6', 7: '7', 8: '8',
                  9: '9', 10: '10', 11: 'J', 12: 'Q', 13: 'K', 14: 'A'}
    
    details = []
    details.append("Cards: " + ", ".join([f"{rank_names[c.rank_value]}{c.suit}" for c in cards]))
    
    # Find pairs, trips, quads
    for rank_val, count in rank_counts.most_common():
        if count == 4:
            details.append(f"Four {rank_names[rank_val]}s!")
        elif count == 3:
            details.append(f"Three {rank_names[rank_val]}s")
        elif count == 2:
            details.append(f"Pair of {rank_names[rank_val]}s")
    
    # Check flush
    if len(set(suits)) == 1:
        details.append(f"All {suits[0]} (Flush!)")
    
    # Check straight
    sorted_ranks = sorted(ranks)
    is_straight = (sorted_ranks[-1] - sorted_ranks[0] == 4 and len(set(sorted_ranks)) == 5)
    is_ace_low = sorted_ranks == [2, 3, 4, 5, 14]
    if is_straight or is_ace_low:
        details.append("Sequential ranks (Straight!)")
    
    return "\n".join(details)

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
        self.phase = "BETTING"  # BETTING, DRAWING, SHOWDOWN
        self.deck = Deck()
        self.player_hand = []
        self.cpu_hand = []
        self.player_selected = set()  # Indices of selected cards
        self.result_message = ""
        self.message_timer = 0
        
        # Chip system
        self.player_chips = 10
        self.cpu_chips = 10
        self.current_bet = 0
        self.player_bet = 0
        self.cpu_bet = 0
        
        # Analysis info for display
        self.player_hand_rank = (0, [])
        self.cpu_hand_rank = (0, [])
        self.player_details = ""
        self.cpu_details = ""
        self.comparison_text = ""
        
        # UI Buttons
        self.deal_button = Button(100, 650, 100, 50, "DEAL", BLUE)
        self.draw_button = Button(220, 650, 100, 50, "DRAW", BLUE)
        self.bet_1_button = Button(350, 650, 50, 50, "BET 1", GRAY)
        self.bet_5_button = Button(410, 650, 50, 50, "BET 5", GRAY)
        self.check_button = Button(470, 650, 70, 50, "CHECK", GRAY)
        self.easy_button = Button(1300, 50, 120, 40, "EASY", GRAY)
        self.hard_button = Button(1430, 50, 120, 40, "HARD", GRAY)
        
        self.deal_new_game()
    
    def deal_new_game(self):
        # Reset bets and check if game can continue
        if self.player_chips <= 0 or self.cpu_chips <= 0:
            self.player_chips = 10
            self.cpu_chips = 10
        
        self.deck = Deck()
        self.deck.shuffle()
        self.player_hand = self.deck.deal(5)
        self.cpu_hand = self.deck.deal(5)
        self.player_selected = set()
        self.current_bet = 0
        self.player_bet = 0
        self.cpu_bet = 0
        self.phase = "BETTING"
        self.result_message = ""
        self.message_timer = 0
    
    def toggle_difficulty(self, new_difficulty):
        self.difficulty = new_difficulty
    
    def player_bet_chips(self, amount):
        if self.phase != "BETTING":
            return
        if amount <= self.player_chips:
            self.player_bet = amount
            self.player_chips -= amount
            self.current_bet = amount
            # CPU automatically bets
            self.cpu_auto_bet()
    
    def player_check(self):
        if self.phase != "BETTING":
            return
        # CPU matches player's bet
        if self.current_bet > self.cpu_chips:
            self.cpu_bet = self.cpu_chips
            self.cpu_chips = 0
        else:
            self.cpu_bet = self.current_bet
            self.cpu_chips -= self.current_bet
        
        # Move to drawing phase
        self.phase = "DRAWING"
    
    def cpu_auto_bet(self):
        # CPU matches player's bet
        if self.current_bet > self.cpu_chips:
            self.cpu_bet = self.cpu_chips
            self.cpu_chips = 0
        else:
            self.cpu_bet = self.current_bet
            self.cpu_chips -= self.current_bet
        
        # Move to drawing phase
        self.phase = "DRAWING"
    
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
        
        self.player_hand_rank = evaluate_hand(self.player_hand)
        self.cpu_hand_rank = evaluate_hand(self.cpu_hand)
        
        # Get detailed analysis
        self.player_details = get_hand_details(self.player_hand)
        self.cpu_details = get_hand_details(self.cpu_hand)
        
        pot = self.player_bet + self.cpu_bet
        
        # Build comparison text
        player_name = get_hand_name(self.player_hand_rank[0])
        cpu_name = get_hand_name(self.cpu_hand_rank[0])
        
        self.comparison_text = f"Your Hand: {player_name} (Rank {self.player_hand_rank[0]})\n"
        self.comparison_text += f"CPU Hand: {cpu_name} (Rank {self.cpu_hand_rank[0]})\n\n"
        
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
        
        self.message_timer = 300  # Display for 5 seconds at 60 FPS
    
    def draw(self):
        screen.fill(GREEN)
        
        # Draw chip counts
        chip_text = font_small.render(f"Your Chips: {self.player_chips}  |  CPU Chips: {self.cpu_chips}", True, WHITE)
        screen.blit(chip_text, (350, 10))
        
        # Draw difficulty buttons
        self.easy_button.draw(screen)
        self.hard_button.draw(screen)
        
        difficulty_text = font_small.render(f"Difficulty: {self.difficulty.name}", True, WHITE)
        screen.blit(difficulty_text, (1200, 10))
        
        # Draw CPU hand (face down)
        cpu_label = font_small.render("CPU HAND", True, WHITE)
        screen.blit(cpu_label, (50, 20))
        for i, card in enumerate(self.cpu_hand):
            x = 50 + i * 70
            y = 50
            is_revealed = self.phase == "SHOWDOWN"
            card.draw(screen, x, y, facedown=not is_revealed)
        
        # Draw pot and current bet
        pot_text = font_small.render(f"Pot: {self.player_bet + self.cpu_bet}  |  Current Bet: {self.current_bet}", True, YELLOW)
        screen.blit(pot_text, (350, 180))
        
        # Draw player hand
        player_label = font_small.render("YOUR HAND", True, WHITE)
        screen.blit(player_label, (50, 280))
        for i, card in enumerate(self.player_hand):
            x = 50 + i * 70
            y = 310
            selected = i in self.player_selected
            card.draw(screen, x, y, selected=selected, facedown=False)
        
        # Draw buttons based on phase
        self.deal_button.draw(screen)
        
        if self.phase == "BETTING":
            self.bet_1_button.draw(screen)
            self.bet_5_button.draw(screen)
            self.check_button.draw(screen)
            info_text = font_small.render("Place your bet or CHECK", True, WHITE)
            screen.blit(info_text, (560, 655))
        elif self.phase == "DRAWING":
            self.draw_button.draw(screen)
            info_text = font_small.render("Click cards to select, then DRAW to exchange", True, WHITE)
            screen.blit(info_text, (350, 655))
        
        # Draw phase info and results
        if self.phase == "SHOWDOWN" and self.result_message:
            result_color = (0, 255, 0) if "WIN" in self.result_message else (255, 0, 0) if "LOSE" in self.result_message else YELLOW
            result_text = font_large.render(self.result_message, True, result_color)
            result_rect = result_text.get_rect(center=(300, 500))
            screen.blit(result_text, result_rect)
        
        # Draw analysis panel on the right side
        self._draw_analysis_panel()
        
        pygame.display.flip()
    
    def _draw_analysis_panel(self):
        """Draw the hand analysis panel on the right side"""
        panel_x = 900
        panel_y = 50
        panel_width = 680
        panel_height = 650
        
        # Draw panel background
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        pygame.draw.rect(screen, (20, 20, 20), panel_rect)
        pygame.draw.rect(screen, WHITE, panel_rect, 2)
        
        # Title
        title = font_medium.render("Hand Analysis", True, YELLOW)
        screen.blit(title, (panel_x + 20, panel_y + 10))
        
        y_offset = panel_y + 50
        
        # Player analysis
        if self.player_hand:
            player_title = font_small.render("YOUR HAND:", True, (0, 255, 0))
            screen.blit(player_title, (panel_x + 20, y_offset))
            y_offset += 30
            
            if self.phase == "SHOWDOWN":
                # Show full analysis in showdown
                player_rank_name = get_hand_name(self.player_hand_rank[0])
                rank_text = font_small.render(f"Result: {player_rank_name}", True, WHITE)
                screen.blit(rank_text, (panel_x + 20, y_offset))
                y_offset += 30
                
                # Show details
                for line in self.player_details.split('\n'):
                    detail_text = font_small.render(line, True, LIGHT_GRAY)
                    screen.blit(detail_text, (panel_x + 30, y_offset))
                    y_offset += 25
            else:
                # During play, show current analysis
                current_rank = evaluate_hand(self.player_hand)
                rank_name = get_hand_name(current_rank[0])
                rank_text = font_small.render(f"Current: {rank_name}", True, WHITE)
                screen.blit(rank_text, (panel_x + 20, y_offset))
                y_offset += 30
                
                details = get_hand_details(self.player_hand)
                for line in details.split('\n'):
                    detail_text = font_small.render(line, True, LIGHT_GRAY)
                    screen.blit(detail_text, (panel_x + 30, y_offset))
                    y_offset += 25
        
        y_offset += 20
        
        # CPU analysis (only show in showdown)
        if self.cpu_hand and self.phase == "SHOWDOWN":
            cpu_title = font_small.render("CPU HAND:", True, (255, 100, 100))
            screen.blit(cpu_title, (panel_x + 20, y_offset))
            y_offset += 30
            
            cpu_rank_name = get_hand_name(self.cpu_hand_rank[0])
            rank_text = font_small.render(f"Result: {cpu_rank_name}", True, WHITE)
            screen.blit(rank_text, (panel_x + 20, y_offset))
            y_offset += 30
            
            # Show details
            for line in self.cpu_details.split('\n'):
                detail_text = font_small.render(line, True, LIGHT_GRAY)
                screen.blit(detail_text, (panel_x + 30, y_offset))
                y_offset += 25
            
            y_offset += 20
            
            # Comparison
            if self.comparison_text:
                comp_title = font_small.render("COMPARISON:", True, YELLOW)
                screen.blit(comp_title, (panel_x + 20, y_offset))
                y_offset += 30
                
                for line in self.comparison_text.split('\n'):
                    comp_text = font_small.render(line, True, WHITE)
                    screen.blit(comp_text, (panel_x + 30, y_offset))
                    y_offset += 25
        elif self.phase != "SHOWDOWN":
            # Show what phase we're in
            phase_text = font_small.render("CPU cards hidden until showdown", True, GRAY)
            screen.blit(phase_text, (panel_x + 20, y_offset))
            y_offset += 30
            
            # Show hand ranking reference
            y_offset += 20
            ref_title = font_small.render("HAND RANKINGS (Highest to Lowest):", True, YELLOW)
            screen.blit(ref_title, (panel_x + 20, y_offset))
            y_offset += 30
            
            rankings = [
                "8. Straight Flush",
                "7. Four of a Kind",
                "6. Full House",
                "5. Flush",
                "4. Straight",
                "3. Three of a Kind",
                "2. Two Pair",
                "1. One Pair",
                "0. High Card"
            ]
            
            for rank in rankings:
                rank_text = font_small.render(rank, True, LIGHT_GRAY)
                screen.blit(rank_text, (panel_x + 30, y_offset))
                y_offset += 25
    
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
            # Betting phase buttons
            elif game.phase == "BETTING":
                if game.bet_1_button.is_clicked(mouse_pos):
                    game.player_bet_chips(1)
                elif game.bet_5_button.is_clicked(mouse_pos):
                    game.player_bet_chips(5)
                elif game.check_button.is_clicked(mouse_pos):
                    game.player_check()
            # Drawing phase
            elif game.draw_button.is_clicked(mouse_pos) and game.phase == "DRAWING":
                game.player_draw()
            # Card clicks during drawing
            elif game.phase == "DRAWING":
                for i in range(5):
                    card_x = 50 + i * 70
                    card_y = 310
                    card_rect = pygame.Rect(card_x, card_y, 60, 90)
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
