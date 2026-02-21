import sys

from division_game.libs.logging import logger
from division_game.libs.misc.std_logger import StdLogger


@logger.catch(onerror=lambda _: sys.exit(1))
def main() -> None:
	sys.stdout = StdLogger(level="INFO")
	sys.stderr = StdLogger(level="ERROR")


if __name__ == "__main__":
	main()
