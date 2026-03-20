from typing import Literal, Optional

from PyQt6.QtCore import QObject, QTimer, pyqtSlot
from PyQt6.QtWidgets import QPushButton

from division_game.ai.ai import AlphaBeta, MiniMax, SearchAlgoBase
from division_game.domain import Move
from division_game.models.game_model import GameModel
from division_game.settings import AI_PLAYER_MOVE_DELAY_MS

Algo = Literal["minimax", "alpha_beta"]


class PlayerBase(QObject):
	name: str
	player_id: Literal[0, 1]
	current_player_id: Optional[Literal[0, 1]]

	def __init__(self, name, player_id: Literal[0, 1], game_model: GameModel):
		super().__init__()
		self.name = name
		self.player_id = player_id
		self.game_model = game_model
		self.current_player_id = None


class HumanPlayer(PlayerBase):
	move_buttons: dict[Move, QPushButton]

	def __init__(
		self,
		name,
		player_id: Literal[0, 1],
		game_model: GameModel,
		move_buttons: dict[Move, QPushButton],
	):
		super().__init__(name, player_id, game_model)
		self.move_buttons = move_buttons
		self.bind_signals()

	def bind_signals(self) -> None:
		for button in self.move_buttons.values():
			button.clicked.connect(self.on_move_button_clicked)

	@pyqtSlot()
	def on_move_button_clicked(self) -> None:
		clicked_button = self.sender()
		selected_move = None
		for move, button in self.move_buttons.items():
			if button == clicked_button:
				selected_move = move
				break
		if selected_move is None:
			raise Exception(
				f"No move found for button: {clicked_button.objectName()}"
			)
		self.make_move(selected_move)

	def make_move(self, move: Move):
		if self.current_player_id != self.player_id:
			return
		self.game_model.apply_move(self.player_id, move)


class ComputerPlayer(PlayerBase):
	"""AI-controlled player that automatically selects and applies moves.

	Wraps a search algorithm (Minimax or Alpha-Beta pruning) and hooks into
	the game model's turn signal to trigger moves automatically when it is
	this player's turn.

	Attributes:
		Algo: Literal type alias for the supported algorithm names.
	"""

	# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6

	def __init__(
		self,
		name: str,
		player_id: Literal[0, 1],
		game_model: GameModel,
		algo: Algo = "alpha_beta",
	):
		"""Initialize the computer player and connect to the game model.

		Args:
			name: Display name of the player.
			player_id: Index of this player (0 or 1).
			game_model: The shared game model instance.
			algo: Search algorithm to use. Defaults to "alpha_beta".
		"""
		# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
		super().__init__(name, player_id, game_model)
		self._algo = algo
		self._search = self._build_search(algo)
		game_model.current_player_id_changed.connect(
			self._on_current_player_changed
		)

	def _build_search(self, algo: Algo) -> SearchAlgoBase:
		"""Instantiate the search algorithm for the given name.

		Args:
			algo: The algorithm to build — "minimax" or "alpha_beta".

		Returns:
			A configured search algorithm instance bound to this player's index.
		"""
		# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
		return (
			AlphaBeta(max_player_idx=self.player_id)
			if algo == "alpha_beta"
			else MiniMax(max_player_idx=self.player_id)
		)

	@property
	def nodes_evaluated(self) -> int:
		return self._search.nodes_evaluated

	def set_algorithm(self, algo: Algo) -> None:
		"""Switch the search algorithm at runtime.

		Args:
			algo: The algorithm to switch to — "minimax" or "alpha_beta".
		"""
		# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
		self._algo = algo
		self._search = self._build_search(algo)

	@pyqtSlot(int)
	def _on_current_player_changed(self, current_id: int) -> None:
		"""Slot called when the active player changes.

		Ignores the signal if it is not this player's turn. Otherwise,
		defers the move via QTimer to allow the UI to update first and
		avoid re-entering during signal emission.

		Args:
			current_id: The player ID of whoever's turn it just became.
		"""
		# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
		if current_id != self.player_id:
			return
		expected_session_id = self.game_model.session_id
		QTimer.singleShot(
			AI_PLAYER_MOVE_DELAY_MS,
			lambda: self.make_automove(expected_session_id),
		)

	def make_automove(self, expected_session_id: int | None = None) -> None:
		"""Compute and apply the best move for the current game state.

		Builds a game tree from the current state, runs the search algorithm,
		and applies the resulting move to the game model. Does nothing if:
		- It is no longer this player's turn (guards against deferred stale calls).
		- The game state is missing or already terminal.
		- The search returns no valid move.
		"""
		# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
		if (
			expected_session_id is not None
			and expected_session_id != self.game_model.session_id
		):
			return

		if self.game_model.current_player_id != self.player_id:
			return

		if (
			self.game_model.current_state is None
			or self.game_model.current_state.terminal
			or self.game_model.game_tree is None
		):
			return

		result = self._search.compute(
			self.game_model.game_tree.root, is_maximizing=True
		)
		if result.move is not None:
			self.game_model.apply_move(self.player_id, result.move)
