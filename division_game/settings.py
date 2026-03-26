from datetime import timedelta
from pathlib import Path

# Logs
LOGS_DIR = "logs"
LOGS_LIFETIME = timedelta(days=3)

# Qt
STYLESHEET_PATH = Path() / "division_game" / "resources" / "style.qss"

# Game settings
INITIAL_NUMBER_RANGE = (2_000_000, 3_000_000)
NUMBER_MIN_VALUE = 2
ALLOWED_FACTORS = [2, 3, 4]
NUMBER_OF_CHOICE = 5
HUMAN_PLAYER_IDX = 0
AI_PLAYER_IDX = 1

# AI
AI_MAX_DEPTH = 6
HEURISTIC_WIN_MULTIPLIER = 1000.0
HEURISTIC_BANK_MULTIPLIER = 0.5

# UI
AI_PLAYER_MOVE_DELAY_MS = 1000
