import sys

from division_game.libs.logging import logger


class StdLogger:
	def __init__(self, level="INFO"):
		self.level = level

	def write(self, msg):
		if stripped_msg := msg.strip():
			logger.opt(depth=1).log(self.level, stripped_msg)

	def flush(self):
		sys.__stdout__.flush()
