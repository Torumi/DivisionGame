"""division_game.models.game_tree.move

This module defines the set of legal moves in the game.

A move represents dividing the current number by one of the allowed
factors. The enum values are stored as strings so they can be easily
serialized (e.g., to JSON) and mapped from a numeric factor via
`Move(str(factor))`.
"""
# AI generated and human reviewed docstring. ChatGPT, 2026, GPT-5.2

from enum import Enum


class Move(Enum):
	"""Legal moves available to a player.

	Each move corresponds to dividing the current number by a fixed factor.

	Notes
	-----
	- Enum values are integers.
	- To convert a factor to a move, use: `Move(factor)`.
	"""

	# AI generated and human reviewed docstring. ChatGPT, 2026, GPT-5.2

	DIVIDE_BY_2 = 2
	DIVIDE_BY_3 = 3
	DIVIDE_BY_4 = 4
