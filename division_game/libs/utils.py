import functools
import re
import time
from collections.abc import Callable
from typing import Optional

import numpy as np

from division_game.settings import (
	ALLOWED_FACTORS,
	INITIAL_NUMBER_RANGE,
	NUMBER_OF_CHOICE,
)

generator = np.random.default_rng()


def get_numbers_variants() -> np.ndarray[tuple[int], np.dtype[np.uint32]]:
	min_val, max_val = INITIAL_NUMBER_RANGE
	values_range = np.arange(min_val, max_val + 1, dtype=np.uint32)
	mask = np.full_like(values_range, True, dtype=bool)
	for factor in ALLOWED_FACTORS:
		mask &= values_range % factor == 0
	return values_range[mask]


NUMBER_VARIANTS: np.ndarray[tuple[int], np.dtype[np.uint32]] = (
	get_numbers_variants()
)


def get_initial_number_choice(length: int = NUMBER_OF_CHOICE) -> list[int]:
	return generator.choice(NUMBER_VARIANTS, length, replace=False).tolist()


def format_number(number: int | float, whole_sep: str = " ") -> str:

	if re.findall(r"[\d.]", str(whole_sep)):
		raise ValueError(
			"Invalid separator: must not contain digits or decimal point (.)"
		)

	number_str = str(number)
	if "." in number_str:
		whole, fraction = number_str.split(".")
	else:
		whole, fraction = number_str, ""

	whole_chunks = [
		whole[::-1][i : i + 3][::-1] for i in range(0, len(whole), 3)
	][::-1]
	if fraction:
		return f"{whole_sep.join(whole_chunks)}.{fraction}"
	else:
		return whole_sep.join(whole_chunks)


def str_to_num(number_str: str) -> int | float:
	number_str = re.sub(r"[^0-9\.]*", "", number_str)
	if "." in number_str:
		return float(number_str)
	else:
		return int(number_str)


def measure_time(
	name: Optional[str] = None,
	callback: Optional[Callable[[float], ...]] = None,
):
	def decorator(func: Callable[..., ...]) -> Callable[..., ...]:
		nonlocal name
		if name is None:
			name = func.__name__

		@functools.wraps(func)
		def wrapper(*args, **kwargs):
			start_time = time.perf_counter()
			result = func(*args, **kwargs)
			end_time = time.perf_counter()
			execution_time = (end_time - start_time) * 1000
			if name:
				print(f"{name}: {execution_time:.3f} ms")
			if callback is not None:
				callback(execution_time)
			return result

		return wrapper

	return decorator
