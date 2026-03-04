from typing import Optional

from PyQt6.QtCore import QObject, pyqtSignal


class GameModel(QObject):
	_current_number: Optional[int]
	_current_player_id: Optional[int]
	current_number_changed = pyqtSignal(int)
	current_player_id_changed = pyqtSignal(int)

	def __init__(self):
		super().__init__()
		self._current_number = None
		self._current_player_id = None

	@property
	def current_number(self) -> int:
		return self._current_number

	@current_number.setter
	def current_number(self, value: int) -> None:
		self._current_number = value
		self.current_number_changed.emit(self._current_number)

	@property
	def current_player_id(self) -> int:
		return self._current_player_id

	@current_player_id.setter
	def current_player_id(self, value: int) -> None:
		self._current_player_id = value
		self.current_player_id_changed.emit(self._current_player_id)

	@property
	def is_ready(self) -> bool:
		return all(
			(
				self.current_number is not None,
				self.current_player_id is not None,
			)
		)
