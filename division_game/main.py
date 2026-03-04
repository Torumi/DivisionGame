import os
import sys
from typing import Optional

from PyQt6.QtCore import PYQT_VERSION_STR, QT_VERSION_STR, pyqtSlot
from PyQt6.QtWidgets import QApplication, QMainWindow

from division_game.forms.MainWindowForm import Ui_MainWindow
from division_game.libs.logger import logger
from division_game.libs.utils import (
	format_number,
	get_initial_number_choice,
	str_to_num,
)
from division_game.models.game_model import GameModel
from division_game.models.game_tree import Move
from division_game.models.player import HumanPlayer, PlayerBase
from division_game.settings import STYLESHEET_PATH


class MainWindow(QMainWindow, Ui_MainWindow):
	player_1: PlayerBase
	player_2: PlayerBase
	players_map: dict[int, PlayerBase]
	current_player_template: Optional[str] = None

	def __init__(self):
		QMainWindow.__init__(self)
		self.setupUi(self)
		self._setup_stylesheet()
		self.current_player_template = self.current_palyer_label.text()
		self.game_model = GameModel()
		self.player_1 = HumanPlayer(
			"Human Player 1",
			0,
			{
				Move.DIVIDE_BY_2: self.divide_2_button,
				Move.DIVIDE_BY_3: self.divide_3_button,
				Move.DIVIDE_BY_4: self.divide_4_button,
			},
		)
		self.player_2 = HumanPlayer(
			"Human Player 2",
			1,
			{
				Move.DIVIDE_BY_2: self.divide_2_button,
				Move.DIVIDE_BY_3: self.divide_3_button,
				Move.DIVIDE_BY_4: self.divide_4_button,
			},
		)
		self.players_map: dict[int, PlayerBase] = {
			self.player_1.player_id: self.player_1,
			self.player_2.player_id: self.player_2,
		}
		self.bind_signals()
		self.init_ui_fields()

	def bind_signals(self):
		self.continue_button.clicked.connect(self.on_initial_number_chosen)
		self.player1_button.clicked.connect(self.on_player_1_chosen)
		self.player2_button.clicked.connect(self.on_player_2_chosen)
		self.game_model.current_number_changed.connect(
			self.on_current_number_changed
		)
		self.game_model.current_player_id_changed.connect(
			self.on_current_player_changed
		)

	def init_ui_fields(self):
		choices = [format_number(i) for i in get_initial_number_choice()]
		logger.info(f"Initial number choices: {choices}")
		self.starting_number_combo.addItems(choices)
		logger.info(
			f"Set player names: {self.player_1.name}; {self.player_2.name}"
		)
		self.player1_button.setText(self.player_1.name)
		self.player2_button.setText(self.player_2.name)
		self.player1_score_label.setText(
			self.player1_score_label.text().format(self.player_1.name)
		)
		self.player2_score_label.setText(
			self.player2_score_label.text().format(self.player_2.name)
		)

	@pyqtSlot()
	def on_initial_number_chosen(self):
		self.game_model.current_number = str_to_num(
			self.starting_number_combo.currentText()
		)
		print(f"Initial number chosen: {self.game_model.current_number}")
		self.stackedWidget.setCurrentIndex(
			self.stackedWidget.indexOf(self.player_choice_page)
		)

	@pyqtSlot()
	def on_player_1_chosen(self):
		self.on_player_choice_made(self.player_1.player_id)

	@pyqtSlot()
	def on_player_2_chosen(self):
		self.on_player_choice_made(self.player_2.player_id)

	def on_player_choice_made(self, player_index: int):
		self.game_model.current_player_id = player_index
		self.stackedWidget.setCurrentIndex(
			self.stackedWidget.indexOf(self.main_game_page)
		)

	@pyqtSlot(int)
	def on_current_number_changed(self, number: int):
		self.current_number_value.setText(format_number(number))

	@pyqtSlot(int)
	def on_current_player_changed(self, player_id: int):
		current_player = self.players_map[player_id]
		self.current_palyer_label.setText(
			self.current_player_template.format(current_player.name)
		)

	def _setup_stylesheet(self):
		with open(STYLESHEET_PATH) as f:
			self.setStyleSheet(f.read())


def main() -> None:
	logger.debug(os.getcwd())
	logger.debug(
		f"Python: {sys.version}, PyQt6: {PYQT_VERSION_STR}, Qt6: {QT_VERSION_STR}"
	)
	app = QApplication(sys.argv)
	window = MainWindow()
	window.show()
	sys.exit(app.exec())
