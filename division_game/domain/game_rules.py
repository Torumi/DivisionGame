"""division_game.domain.game_rules

Pure game-rule application for the Division Game.

This module defines `GameRules`, a stateless rules engine responsible for:
- validating whether a move is legal from a given `State`,
- applying a move to produce the next `State`,
- computing the set of possible moves from a state.

The rules layer is intentionally independent from the game-tree/search layer.
It operates purely on domain objects (`State`, `Move`) and does not reference
`Node` or `GameTree`.
"""
# AI generated and human reviewed docstring. ChatGPT, 2026, GPT-5.2

from typing import Literal, overload

from division_game import settings
from division_game.domain.move import Move
from division_game.domain.state import State
from division_game.libs.logger import logger


class GameRules:
	"""Stateless game rules engine.

	The `GameRules` class provides pure functions for working with the domain
	model:

	- `apply_move(state, move, player_idx)` returns the next `State` after
	applying the selected move and updating scores/bank according to the
	specification.

	- `get_possible_moves(state)` returns the list of legal `Move` values
	available from the provided state.

	Notes
	-----
	This class is intentionally stateless and exposes only `@staticmethod`
	methods.
	"""

	# AI generated and human reviewed docstring. ChatGPT, 2026, GPT-5.2

	@staticmethod
	def apply_move(
		state: State, move: Move, player_idx: Literal[0, 1]
	) -> State:
		"""Apply a move to a state and return the resulting state.

		Parameters
		----------
		state:
			Current game state.

		move:
			The selected move to apply.

		player_idx:
			Index of the player who performs the move (0 or 1).

		Returns
		-------
		State
			The next state after applying the move, including updated scores,
			bank, and meta flags (`was_deadlock`, `terminal`).

		Raises
		------
		RuntimeError
			If the provided state is terminal.

		ValueError
			If the move is illegal from the given state, or if `player_idx` is
			not 0 or 1.
		"""
		# AI generated and human reviewed docstring. ChatGPT, 2026, GPT-5.2

		if GameRules.is_terminal(state):
			raise RuntimeError("Cannot apply move: state is terminal.")

		if move not in GameRules.get_possible_moves(state):
			raise ValueError(f"Move {move.name} not allowed from this state.")

		if player_idx not in (0, 1):
			raise ValueError(
				f"Player index {player_idx} not allowed - use 0 or 1."
			)
		number = state.number // move.value
		player_score = list(state.player_score)
		bank_score = state.bank_score
		new_state = State(
			number=number, player_score=player_score, bank_score=bank_score
		)
		is_deadlock = GameRules.is_deadlock(new_state)

		if is_deadlock:
			logger.info(f"Deadlock detected: {number}")
			number = int(12 * (round(number / 12) or 1))
			bank_score -= 1
		else:
			if number % 2 == 0:
				player_score[(player_idx + 1) % 2] += 1
			else:
				player_score[player_idx] += 1

			if number % 5 == 0:
				bank_score += 1

		# Terminal rule.
		if GameRules.is_terminal(number):
			logger.info(f"Terminal value reached: {number}")
			player_score[player_idx] += bank_score
			bank_score = 0

		return State(
			number=number,
			player_score=tuple(player_score),
			bank_score=bank_score,
		)

	@staticmethod
	def get_possible_moves(state: State) -> list[Move]:
		"""Return all legal moves available from the provided state.

		Parameters
		----------
		state:
			Current game state.

		Returns
		-------
		list[Move]
			List of legal moves. Returns an empty list for terminal states.
		"""
		# AI generated and human reviewed docstring. ChatGPT, 2026, GPT-5.2

		if GameRules.is_terminal(state):
			return []

		return [
			Move(factor)
			for factor in settings.ALLOWED_FACTORS
			if state.number % factor == 0
		]

	@overload
	@staticmethod
	def is_terminal(state: State) -> bool: ...

	@overload
	@staticmethod
	def is_terminal(number: int) -> bool: ...

	@staticmethod
	def is_terminal(state_or_number: State | int) -> bool:
		"""Check if the provided state is terminal."""
		number = (
			state_or_number
			if isinstance(state_or_number, int)
			else state_or_number.number
		)
		return number <= settings.NUMBER_MIN_VALUE

	@staticmethod
	def is_deadlock(state: State) -> bool:
		"""Check if the provided state is a deadlock."""
		return len(
			GameRules.get_possible_moves(state)
		) == 0 and not GameRules.is_terminal(state)
