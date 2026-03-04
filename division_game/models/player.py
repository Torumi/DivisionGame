from typing import Literal

from PyQt6.QtCore import QObject
from PyQt6.QtWidgets import QPushButton

from division_game.models.game_tree import Move


class PlayerBase(QObject):
	name: str
	player_id: int

	def __init__(self, name, player_id: Literal[0, 1]):
		super().__init__()
		self.name = name
		self.player_id = player_id


class HumanPlayer(PlayerBase):
	move_buttons: dict[Move, QPushButton]

	def __init__(
		self,
		name,
		player_id: Literal[0, 1],
		move_buttons: dict[Move, QPushButton],
	):
		super().__init__(name, player_id)
		self.move_buttons = move_buttons

	def bind_signals(self) -> None:
		for button in self.move_buttons.values():
			button.clicked.connect(self.on_move_button_clicked)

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
		pass


class ComputerPlayer(PlayerBase):
	pass
