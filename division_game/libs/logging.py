import os
import sys
from datetime import datetime

from loguru import logger

from division_game.settings import LOGS_DIR

current_time = datetime.now()

if not os.path.isdir(LOGS_DIR):
	os.makedirs(LOGS_DIR, exist_ok=True)
log_file_path = os.path.join(
	LOGS_DIR,
	"division_game_{}.log".format(current_time.strftime("%d.%m.%y-%H.%M.%S")),
)


def create_logger() -> None:
	logger.remove()
	logger.add(
		log_file_path, rotation="50 MB", backtrace=True, diagnose=True
	)  # Automatically rotate too big file
	logger.add(
		sys.__stdout__,
		colorize=True,
		format="[<green>{time:HH:mm:ss}</green>] <level>{message}</level>",
		level="INFO",
	)
	logger.info("Started at {}", current_time.strftime("%d.%m.%y-%H.%M.%S"))
	logger.catch()


create_logger()
