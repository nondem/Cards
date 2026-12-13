# Poker & Card Room — Multi-Variant Suite

A single-file, desktop card game suite built with **Python** and **Pygame**. Play against a CPU opponent across seven classic casino card games, all in one window — switch variants on the fly, toggle CPU difficulty, and track your session stats.

## Games Included

| Variant | How it plays |
|---|---|
| **5-Card Draw** | Classic draw poker — bet, discard up to 3 cards, showdown. |
| **Video Poker** | Jacks-or-Better paytable (up to 250x for a Royal Flush). |
| **2-7 Triple Draw** | Lowball — lowest hand wins, aces high, straights/flushes count against you. Up to 3 draw rounds. |
| **5-Card Stud** | Two rounds of betting with revealed cards. |
| **Texas Hold'em** | Hole cards + community board; best 5-card hand wins. |
| **3-Card Poker** | Ante/Play betting with dealer-qualification (Queen-high) and Pair Plus payouts. |
| **Blackjack (21)** | Hit, Stand, Double, and Split; natural 21 pays 3:2; dealer stands on 17+. |

## Features

- **One window, seven games** — variant selector buttons across the top bar; switching resets bankrolls and deals a fresh hand.
- **Two CPU difficulties** — *Easy* (random discards) and *Hard* (heuristic strategy: keeps pairs, chases lowball hands, plays proper dealer rules in blackjack).
- **Chip economy** — both sides start with 20 chips; bankrolls auto-reset when a side goes broke.
- **Session telemetry** — per-variant hand count, win count, current streak, and best streak, shown live in the UI.
- **In-game reference panels** — hand rankings, paytables, and variant-specific rules are rendered on screen so you never need a cheat sheet.
- **Keyboard + mouse controls** — full keyboard shortcuts alongside clickable buttons and card selection.

## Getting Started

### Prerequisites

- Python 3.9+
- Pygame

### Install & Run

```bash
# (optional) create a virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

pip install pygame
python main.py
```

The game runs at 1520×750 at 60 FPS. Card artwork is loaded from the `assets/` folder (e.g. `ace_of_spades.png`); if an image is missing, a placeholder card is drawn automatically, so the game still runs without assets.

## Controls

| Input | Action |
|---|---|
| `1`–`5` | Select/deselect card 1–5 (draw phases) |
| `B` | Bet 1 chip |
| `V` | Bet 5 chips |
| `H` | Hit (Blackjack) |
| `S` | Stand (Blackjack) |
| `Space` / `Enter` | Confirm draw / deal next hand |
| `N` | New hand |
| Mouse | Click variant buttons, difficulty toggle, action buttons, and cards |

## Project Structure

```
Cards/
├── main.py          # Entire game: rules engines, CPU AI, UI, and game loop
└── assets/          # Card face images (PNG)
```

## How It Works

- **Rules engines** — dedicated evaluators per variant: standard 5-card hand ranking, 2-7 lowball scoring, best-5-of-7 for Hold'em, 3-card poker rankings, and blackjack totals with ace handling.
- **CPU AI** — difficulty-aware: random discards on Easy; on Hard it keeps paired ranks, discards high cards in lowball, and follows dealer hit/stand rules in blackjack.
- **UI layer** — a `PokerGame` state machine (BETTING → DRAWING/PLAYER_TURN → SHOWDOWN) drives rendering, with hover effects, phase banners, result messages, and live analysis panels.
