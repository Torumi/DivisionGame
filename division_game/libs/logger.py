import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

from loguru import logger

from division_game.settings import LOGS_DIR, LOGS_LIFETIME


def create_logger() -> None:
	logger.remove()
	logger.add(
		os.path.join(LOGS_DIR, "division_game_{time:DD.MM.YYYY-HH.mm.ss}.log"),
		rotation="50 MB",
		retention=LOGS_LIFETIME,
		backtrace=True,
		diagnose=True,
	)  # Automatically rotate too big file
	logger.add(
		sys.__stdout__,
		colorize=True,
		format="[<green>{time:HH:mm:ss}</green>] <level>{message}</level>",
		level="INFO",
	)


create_logger()
