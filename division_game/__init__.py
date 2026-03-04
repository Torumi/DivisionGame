import sys

from division_game.libs.logger import logger
from division_game.libs.misc.std_logger import StdLogger
from division_game.main import main


@logger.catch(onerror=lambda _: sys.exit(1))
def run():
	sys.stdout = StdLogger(level="INFO")
	sys.stderr = StdLogger(level="ERROR")
	main()
