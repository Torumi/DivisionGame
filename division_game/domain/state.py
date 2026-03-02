"""division_game.domain.state

A compact, immutable snapshot of the game at a particular point in time.
"""
# AI generated and human reviewed docstring. ChatGPT, 2026, GPT-5.2

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class State:
	"""A single game state.

	Attributes
	----------
	number:
		The current number on the board.

	player_score:
		A pair `(p0, p1)` representing the players' scores.

	bank_score:
		The current score stored in the bank.

	was_deadlock:
		Indicates whether a deadlock occurred as a result of applying the move.

	terminal:
		Indicated wether a state is terminal.
	"""

	# AI generated and human reviewed docstring. ChatGPT, 2026, GPT-5.2

	number: int
	player_score: tuple[int, int]
	bank_score: int
	was_deadlock: bool
	terminal: bool

	@classmethod
	def initial(cls, initial_number: int) -> State:
		"""Create the initial (start-of-game) state.

		Parameters
		----------
		initial_number:
			The starting number chosen by the human player.

		Returns
		-------
		State
			A state with both players' scores set to 0 and the bank set to 0
			and `was_deadlock`, `terminal` boolean flags are set to `False`
		"""
		# AI generated and human reviewed docstring. ChatGPT, 2026, GPT-5.2

		return State(
			number=initial_number,
			player_score=(0, 0),
			bank_score=0,
			was_deadlock=False,
			terminal=False,
		)
