from typing import Literal, Optional

from PyQt6.QtCore import QObject, pyqtSlot
from PyQt6.QtWidgets import QPushButton

from division_game.domain import Move
from division_game.models.game_model import GameModel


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
	pass
