from PyQt6.QtCore import QSize
from PyQt6.QtWidgets import QTableWidgetItem, QWidget

from division_game.domain import State
from division_game.forms.GameLogForm import Ui_GameLogForm
from division_game.libs.logger import logger
from division_game.libs.utils import format_number


class GameLogWidget(QWidget, Ui_GameLogForm):
	NUMBER_COL = 0
	PLAYER_COL = 1
	MOVE_COL = 2
	DEADLOCK_COL = 3
	PLAYER1_SCORE_COL = 4
	PLAYER2_SCORE_COL = 5
	BANK_SCORE_COL = 6
	NODES_GEN_COL = 7
	NODES_VISITED_COL = 8
	AVG_COMPUTE_TIME_COL = 9

	def __init__(self, parent=None):
		super().__init__(parent)
		self.setupUi(self)
		self.player_1_score_template = (
			self.game_log_table.horizontalHeaderItem(
				self.PLAYER1_SCORE_COL
			).text()
		)
		self.player_2_score_template = (
			self.game_log_table.horizontalHeaderItem(
				self.PLAYER2_SCORE_COL
			).text()
		)

	def reset(self):
		self.game_log_table.clearContents()
		self.game_log_table.setRowCount(0)
		self.game_log_table.scrollToTop()

	def set_player1_name(self, name: str):
		self.game_log_table.horizontalHeaderItem(
			self.PLAYER1_SCORE_COL
		).setText(self.player_1_score_template.format(name))
		self.game_log_table.resizeColumnToContents(self.PLAYER1_SCORE_COL)

	def set_player2_name(self, name: str):
		self.game_log_table.horizontalHeaderItem(
			self.PLAYER2_SCORE_COL
		).setText(self.player_2_score_template.format(name))
		self.game_log_table.resizeColumnToContents(self.PLAYER2_SCORE_COL)

	def add_log_entry(  # noqa: PLR0913
		self,
		state: State,
		move: str,
		player: str,
		nodes_generated: int,
		nodes_visited: int,
		avg_compute_time: float,
	):
		logger.info(f"""
{state = }
{move = }
{player = }
{nodes_generated = }
{nodes_visited = }
Average compute time = {avg_compute_time:.3f} ms
""")
		row_index = self.game_log_table.rowCount()
		self.game_log_table.insertRow(row_index)
		for i in range(self.game_log_table.columnCount()):
			self.game_log_table.setItem(row_index, i, QTableWidgetItem())
		header = QTableWidgetItem()
		header.setText(str(row_index))
		self.game_log_table.setVerticalHeaderItem(row_index, header)
		self.game_log_table.item(row_index, self.NUMBER_COL).setText(
			format_number(state.number)
		)
		self.game_log_table.item(row_index, self.PLAYER_COL).setText(player)
		self.game_log_table.item(row_index, self.MOVE_COL).setText(move)
		self.game_log_table.item(row_index, self.DEADLOCK_COL).setText(
			str(state.was_deadlock)
		)
		self.game_log_table.item(row_index, self.PLAYER1_SCORE_COL).setText(
			str(state.player_score[0])
		)
		self.game_log_table.item(row_index, self.PLAYER2_SCORE_COL).setText(
			str(state.player_score[1])
		)
		self.game_log_table.item(row_index, self.BANK_SCORE_COL).setText(
			str(state.bank_score)
		)
		self.game_log_table.item(row_index, self.NODES_GEN_COL).setText(
			format_number(nodes_generated)
		)
		self.game_log_table.item(row_index, self.NODES_VISITED_COL).setText(
			format_number(nodes_visited)
		)
		self.game_log_table.item(row_index, self.AVG_COMPUTE_TIME_COL).setText(
			f"{avg_compute_time:.3f} ms"
		)
		self.resize(self.sizeHint())
		self.game_log_table.scrollToBottom()

	def sizeHint(self) -> QSize:
		width = (
			self.verticalLayout_4.contentsMargins().left()
			+ self.verticalLayout_4.contentsMargins().right()
		)
		height = (
			self.verticalLayout_4.contentsMargins().top()
			+ self.verticalLayout_4.contentsMargins().bottom()
			+ self.verticalLayout_4.spacing()
			* (self.verticalLayout_4.count() - 1)
		)
		for i in range(self.game_log_table.columnCount()):
			width += self.game_log_table.columnWidth(i)
		for i in range(self.game_log_table.rowCount()):
			height += self.game_log_table.rowHeight(i)
		width += self.game_log_table.verticalHeader().width()
		height += self.game_log_label.sizeHint().height()
		height += 50
		height += self.game_log_table.horizontalHeader().height()
		height = min(400, height)
		width += 35
		return QSize(width, height)

	def showEvent(self, a0):
		self.resize(self.sizeHint())
		super().showEvent(a0)
