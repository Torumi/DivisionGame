from division_game.libs.singleton import Singleton


class TimeStorage(Singleton):
	times: list[float]

	def __init__(self):
		self.times = []

	def add_time(self, time: float) -> None:
		self.times.append(time)

	def reset(self) -> None:
		self.times = []

	@property
	def total_time(self) -> float:
		return sum(self.times)

	@property
	def avg_time(self) -> float:
		if len(self.times) == 0:
			return 0.0
		return sum(self.times) / len(self.times)
