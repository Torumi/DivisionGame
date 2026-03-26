import os
import sys
from typing import Optional

from PyQt6.QtCore import (
	PYQT_VERSION_STR,
	QT_VERSION_STR,
	Qt,
	pyqtSlot,
)
from PyQt6.QtWidgets import QApplication, QMainWindow

from division_game import settings
from division_game.domain import GameRules, Move, State
from division_game.forms.MainWindowForm import Ui_MainWindow
from division_game.libs.logger import logger
from division_game.libs.time_storage import TimeStorage
from division_game.libs.utils import (
	format_number,
	get_initial_number_choice,
	str_to_num,
)
from division_game.models.game_model import GameModel
from division_game.models.player import (
	Algo,
	ComputerPlayer,
	HumanPlayer,
	PlayerBase,
)
from division_game.settings import STYLESHEET_PATH
from division_game.widgets.game_log_widget import GameLogWidget


class MainWindow(QMainWindow, Ui_MainWindow):
	player_1: HumanPlayer
	player_2: ComputerPlayer
	players_map: dict[int, PlayerBase]
	current_player_template: Optional[str] = None

	def __init__(self):
		QMainWindow.__init__(self)
		self.setupUi(self)
		self.stackedWidget.setCurrentIndex(0)
		self._setup_stylesheet()

		self.current_player_template = self.current_player_label.text()
		self.player1_score_label_template = self.player1_score_label.text()
		self.player2_score_label_template = self.player2_score_label.text()
		self.deadlock_resolved_label_template = (
			self.deadlock_resolved_label.text()
		)

		self.current_number_value_placeholder = (
			self.current_number_value.text()
		)
		self.player1_score_value_placeholder = self.player1_score_value.text()
		self.player2_score_value_placeholder = self.player2_score_value.text()
		self.bank_score_value_placeholder = self.bank_score_value.text()

		self.game_model = GameModel()
		self.game_log_widget = GameLogWidget()

		self.buttons_map = {
			Move.DIVIDE_BY_2: self.divide_2_button,
			Move.DIVIDE_BY_3: self.divide_3_button,
			Move.DIVIDE_BY_4: self.divide_4_button,
		}

		self.player_1 = HumanPlayer(
			"Human Player",
			settings.HUMAN_PLAYER_IDX,
			self.game_model,
			self.buttons_map,
		)
		self.player_2 = ComputerPlayer(
			"AI Player", settings.AI_PLAYER_IDX, self.game_model, "alpha_beta"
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
		self.game_model.current_player_id_changed.connect(
			self.update_current_player, Qt.ConnectionType.QueuedConnection
		)
		self.game_model.player1_score_changed.connect(
			self.on_player1_score_changed
		)
		self.game_model.player2_score_changed.connect(
			self.on_player2_score_changed
		)
		self.game_model.bank_score_changed.connect(self.on_bank_score_changed)
		self.game_model.game_winner_reached.connect(
			self.on_game_winner_reached
		)
		self.game_log_button.clicked.connect(self.game_log_widget.show)
		self.game_model.move_applied.connect(self.update_game_log)
		self.game_model.move_applied.connect(self.update_deadlock_label)
		self.restart_button.clicked.connect(self.restart)
		self.minimax_button.clicked.connect(self.on_minimax_algo_chosen)
		self.alphabeta_button.clicked.connect(self.on_alpha_beta_algo_chosen)

	def init_ui_fields(self):
		self.winner_label.hide()
		self.winner_label.clear()
		self.current_player_label.setText(self.current_player_template)
		self.current_player_label.show()
		self.deadlock_resolved_label.setText("")

		self.current_number_value.setText(
			self.current_number_value_placeholder
		)
		self.player1_score_value.setText(self.player1_score_value_placeholder)
		self.player2_score_value.setText(self.player2_score_value_placeholder)
		self.bank_score_value.setText(self.bank_score_value_placeholder)

		for button in self.buttons_map.values():
			button.setEnabled(False)

		self.player_1.current_player_id = None
		self.player_2.current_player_id = None

		choices = [format_number(i) for i in get_initial_number_choice()]
		logger.info(f"Initial number choices: {choices}")

		self.starting_number_combo.clear()
		self.starting_number_combo.addItems(choices)
		self.starting_number_combo.setCurrentIndex(0)

		logger.info(
			f"Set player names: {self.player_1.name}; {self.player_2.name}"
		)
		self.player1_button.setText(self.player_1.name)
		self.player2_button.setText(self.player_2.name)

		self.player1_score_label.setText(
			self.player1_score_label_template.format(self.player_1.name)
		)
		self.player2_score_label.setText(
			self.player2_score_label_template.format(self.player_2.name)
		)

		self.game_log_widget.set_player1_name(self.player_1.name)
		self.game_log_widget.set_player2_name(self.player_2.name)

		self.stackedWidget.setCurrentIndex(
			self.stackedWidget.indexOf(self.number_choice_page)
		)

	@pyqtSlot()
	def on_initial_number_chosen(self):
		self.game_model.current_number = str_to_num(
			self.starting_number_combo.currentText()
		)
		print(f"Initial number chosen: {self.game_model.current_number}")
		self.stackedWidget.setCurrentIndex(
			self.stackedWidget.indexOf(self.algo_choice_page)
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
		self.game_log_widget.add_log_entry(
			self.game_model.current_state,
			"-",
			"-",
			self.game_model.game_tree_node_counter,
			self.player_2.nodes_visited,
			TimeStorage().avg_time,
		)

	@pyqtSlot()
	def on_minimax_algo_chosen(self):
		self.on_algo_choice_made("minimax")

	@pyqtSlot()
	def on_alpha_beta_algo_chosen(self):
		self.on_algo_choice_made("alpha_beta")

	def on_algo_choice_made(self, algo_name: Algo):
		self.player_2.set_algorithm(algo_name)
		logger.info(f"AI algorithm set to {algo_name}")
		self.stackedWidget.setCurrentIndex(
			self.stackedWidget.indexOf(self.player_choice_page)
		)

	@pyqtSlot(int)
	def on_current_number_changed(self, number: int):
		self.current_number_value.setText(format_number(number))

	@pyqtSlot(int)
	def on_current_player_changed(self, player_id: int):
		current_player = self.players_map[player_id]
		self.current_player_label.setText(
			self.current_player_template.format(current_player.name)
		)
		is_human_player = isinstance(current_player, HumanPlayer)
		self.divide_2_button.setEnabled(is_human_player)
		self.divide_3_button.setEnabled(is_human_player)
		self.divide_4_button.setEnabled(is_human_player)
		if not is_human_player:
			return
		possible_moves = GameRules.get_possible_moves(
			self.game_model.current_state
		)
		for move, button in self.buttons_map.items():
			button.setEnabled(move in possible_moves)

	@pyqtSlot(int)
	def update_current_player(self, player_id: int):
		self.player_1.current_player_id = player_id
		self.player_2.current_player_id = player_id

	@pyqtSlot(int)
	def on_player1_score_changed(self, value: int) -> None:
		self.player1_score_value.setText(str(value))

	@pyqtSlot(int)
	def on_player2_score_changed(self, value: int) -> None:
		self.player2_score_value.setText(str(value))

	@pyqtSlot(int)
	def on_bank_score_changed(self, value: int) -> None:
		self.bank_score_value.setText(str(value))

	@pyqtSlot(int)
	def on_game_winner_reached(self, winner_id: int) -> None:
		winner = self.players_map.get(winner_id)
		if winner:
			text = f'<div style="color:green">{winner.name} wins!</div>'
		else:
			text = '<div style="color:red">Draw!</div>'
		self.winner_label.setText(text)
		self.current_player_label.hide()
		self.winner_label.show()
		for button in self.buttons_map.values():
			button.setEnabled(False)

	@pyqtSlot(State, Move, int)
	def update_game_log(self, state: State, move: Move, player_id: int):
		player_name = self.players_map[player_id].name
		nodes_generated = self.game_model.game_tree_node_counter
		nodes_visited = self.player_2.nodes_visited
		avg_compute_time = TimeStorage().avg_time

		self.game_log_widget.add_log_entry(
			state,
			move.name,
			player_name,
			nodes_generated,
			nodes_visited,
			avg_compute_time,
		)

	@pyqtSlot(State, Move, int)
	def update_deadlock_label(self, state: State, move: Move, player_id: int):
		if state.was_deadlock:
			self.deadlock_resolved_label.setText(
				self.deadlock_resolved_label_template
			)
		else:
			self.deadlock_resolved_label.setText("")

	@pyqtSlot()
	def restart(self):
		logger.info("Restart requested by user")

		self.game_model.reset()
		self.player_2.nodes_visited = 0
		self.game_log_widget.reset()
		TimeStorage().reset()
		self.init_ui_fields()

		logger.info("Application state returned to initial screen")

	def _setup_stylesheet(self):
		with open(STYLESHEET_PATH) as f:
			self.setStyleSheet(f.read())

	def closeEvent(self, a0):
		self.game_log_widget.close()
		super().closeEvent(a0)


def main() -> None:
	logger.debug(os.getcwd())
	logger.debug(
		f"Python: {sys.version}, PyQt6: {PYQT_VERSION_STR}, Qt6: {QT_VERSION_STR}"
	)
	app = QApplication(sys.argv)
	window = MainWindow()
	window.show()
	sys.exit(app.exec())
