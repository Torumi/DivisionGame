from typing import Literal, Optional, TypeAlias

from PyQt6.QtCore import QObject, pyqtSignal

from division_game import settings
from division_game.ai import evaluate
from division_game.domain import GameRules, Move, State
from division_game.libs.logger import logger
from division_game.models.game_tree import GameTree, Node

PlayerIdx: TypeAlias = Literal[0, 1]


class GameModel(QObject):
	_current_player_id: Optional[int]
	_current_state: Optional[State]
	game_tree: Optional[GameTree]
	game_tree_node_counter: int
	session_id: int
	current_number_changed = pyqtSignal(int)
	current_player_id_changed = pyqtSignal(int)
	player1_score_changed = pyqtSignal(int)
	player2_score_changed = pyqtSignal(int)
	bank_score_changed = pyqtSignal(int)
	game_winner_reached = pyqtSignal(int)
	move_applied = pyqtSignal(State, Move, int)

	def __init__(self):
		super().__init__()
		self._current_player_id = None
		self._current_state = None
		self.game_tree = None
		self.game_tree_node_counter = 0
		self.session_id = 0
		logger.info(f"Game model init, session_id={self.session_id}")

	def reset(self) -> None:
		"""Drop the current match state, tree, and invalidate pending async callbacks."""
		self.session_id += 1
		self._current_player_id = None
		self._current_state = None
		self.game_tree = None
		self.game_tree_node_counter = 0
		logger.info(f"Game model reset, new session_id={self.session_id}")

	@property
	def current_number(self) -> int:
		return self.current_state.number

	@current_number.setter
	def current_number(self, value: int) -> None:
		if self.current_state is not None:
			raise ValueError(
				"This setter can only be called before the initial state is set."
			)
		self.current_state = State.initial(value)

	@property
	def current_state(self) -> Optional[State]:
		return self._current_state

	@current_state.setter
	def current_state(self, value: State) -> None:
		self._current_state = value
		self.current_number_changed.emit(self._current_state.number)
		self.player1_score_changed.emit(self._current_state.player_score[0])
		self.player2_score_changed.emit(self._current_state.player_score[1])
		self.bank_score_changed.emit(self._current_state.bank_score)

	@property
	def current_player_id(self) -> int:
		return self._current_player_id

	@current_player_id.setter
	def current_player_id(self, value: int) -> None:
		def on_node_expand(
			node: Node,
			first_player_idx: PlayerIdx,
			depth: int,
		) -> None:
			# external node counter
			self.game_tree_node_counter += 1

			# heuristic evaluation
			if depth == settings.AI_MAX_DEPTH or node.state.terminal:
				node.value = evaluate(
					node, max_player_idx=settings.AI_PLAYER_IDX
				)

		if self.current_player_id is None:
			self.game_tree_node_counter = 0
			self.game_tree = GameTree(
				initial_number=self.current_number,
				first_player_idx=value,
				on_node_expand=on_node_expand,
			)

		self._current_player_id = value
		self.current_player_id_changed.emit(self._current_player_id)

	@property
	def player1_score(self) -> int:
		return self.current_state.player_score[0]

	@property
	def player2_score(self) -> int:
		return self.current_state.player_score[1]

	@property
	def bank_score(self) -> int:
		return self.current_state.bank_score

	def apply_move(self, player_id: PlayerIdx, move: Move) -> None:
		if self._current_state is None:
			raise ValueError("Game model has no initial state yet.")

		logger.info(f"Applying move: {move} for player {player_id}")
		logger.info(f"Current state: {self.current_state}")

		new_state = GameRules.apply_move(self.current_state, move, player_id)
		logger.info(f"New state: {new_state}")

		self.move_applied.emit(new_state, move, player_id)

		if new_state.was_deadlock:
			logger.info(
				f"Deadlock detected: {self.current_state.number // move.value}"
			)
		if new_state.terminal:
			logger.info(f"Terminal value reached: {new_state.number}")

		self.game_tree.apply_move(move)
		self.current_state = new_state
		self.current_player_id = self.next_player_id

		if new_state.terminal:
			self.stop_game()

	def stop_game(self) -> None:
		logger.info("Game stopped")
		logger.info(f"Final state: {self.current_state}")
		if self.player1_score > self.player2_score:
			logger.info("Player 1 won!")
			self.game_winner_reached.emit(0)
		elif self.player2_score > self.player1_score:
			logger.info("Player 2 won!")
			self.game_winner_reached.emit(1)
		else:
			logger.info("Draw!")
			self.game_winner_reached.emit(2)

	@property
	def next_player_id(self) -> int:
		return (self.current_player_id + 1) % 2

	@property
	def is_ready(self) -> bool:
		return all(
			(
				self.current_number is not None,
				self.current_player_id is not None,
			)
		)
