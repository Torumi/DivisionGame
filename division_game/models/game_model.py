from typing import Literal, Optional

from PyQt6.QtCore import QObject, pyqtSignal

from division_game.domain import GameRules, Move, State
from division_game.libs.logger import logger


class GameModel(QObject):
	_current_number: Optional[int]
	_current_player_id: Optional[int]
	_current_state: State
	_player1_score: int = 0
	_player2_score: int = 0
	_bank_score: int = 0
	current_number_changed = pyqtSignal(int)
	current_player_id_changed = pyqtSignal(int)
	player1_score_changed = pyqtSignal(int)
	player2_score_changed = pyqtSignal(int)
	bank_score_changed = pyqtSignal(int)
	game_winner_reached = pyqtSignal(int)

	def __init__(self):
		super().__init__()
		self._current_number = None
		self._current_player_id = None
		self._player1_score = 0
		self._player2_score = 0
		self._bank_score = 0

	@property
	def current_number(self) -> int:
		return self._current_number

	@current_number.setter
	def current_number(self, value: int) -> None:
		self._current_number = value
		self.current_number_changed.emit(self._current_number)

	@property
	def current_state(self) -> State:
		return State(
			self.current_number,
			(self.player1_score, self.player2_score),
			self.bank_score,
		)

	@property
	def current_player_id(self) -> int:
		return self._current_player_id

	@current_player_id.setter
	def current_player_id(self, value: int) -> None:
		self._current_player_id = value
		self.current_player_id_changed.emit(self._current_player_id)

	@property
	def player1_score(self) -> int:
		return self._player1_score

	@player1_score.setter
	def player1_score(self, value: int) -> None:
		self._player1_score = value
		logger.info(f"Set Player 1 score: {self._player1_score}")

		self.player1_score_changed.emit(self._player1_score)

	@property
	def player2_score(self) -> int:
		return self._player2_score

	@player2_score.setter
	def player2_score(self, value: int) -> None:
		self._player2_score = value
		logger.info(f"Set Player 2 score: {self._player2_score}")
		self.player2_score_changed.emit(self._player2_score)

	@property
	def bank_score(self) -> int:
		return self._bank_score

	@bank_score.setter
	def bank_score(self, value: int) -> None:
		self._bank_score = value
		logger.info(f"Set Bank score: {self._bank_score}")

		self.bank_score_changed.emit(self._bank_score)

	def apply_move(self, player_id: Literal[0, 1], move: Move) -> None:
		logger.info(f"Applying move: {move} for player {player_id}")
		logger.info(f"Current state: {self.current_state}")
		new_state = GameRules.apply_move(self.current_state, move, player_id)
		logger.info(f"New state: {new_state}")
		self.current_number = new_state.number
		self.player1_score, self.player2_score = new_state.player_score
		self.bank_score = new_state.bank_score
		self.current_player_id = self.next_player_id
		if GameRules.is_terminal(new_state):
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
