from __future__ import annotations

import math
import operator
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Literal, TypeAlias

from division_game import settings
from division_game.ai.ai import SearchResult
from division_game.libs.time_storage import TimeStorage
from division_game.libs.utils import measure_time

if TYPE_CHECKING:
	from division_game.domain import Move
	from division_game.models.game_tree import Node

PlayerIdx: TypeAlias = Literal[0, 1]


class SearchAlgoBase(ABC):
	"""Abstract base for minimax-style search on a built game tree.

	Subclasses implement ``compute`` and are expected to read ``node.value``
	at terminal nodes or at the depth cutoff. Heuristic evaluation is performed
	during tree construction, not inside the search algorithm.

	Attributes:
		max_player_idx: Player index (0 or 1) whose score is maximized.
	"""

	# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6

	def __init__(self, max_player_idx: PlayerIdx) -> None:
		"""Initialize the search algorithm with a maximizing player index.

		Args:
			max_player_idx: The index of the maximizing player. Must be 0 or 1.

		Raises:
			ValueError: If max_player_idx is not 0 or 1.
		"""
		# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
		if max_player_idx not in (0, 1):
			raise ValueError(
				f"max_player_idx must be 0 or 1, got {max_player_idx}"
			)
		self.max_player_idx = max_player_idx

	@abstractmethod
	def compute(
		self,
		node: Node,
		is_maximizing: bool,
		depth: int = settings.AI_MAX_DEPTH,
	) -> SearchResult:
		"""Search from ``node`` for ``depth`` plies; requires populated ``children``.

		Args:
			node: Root of the subtree to search.
			is_maximizing: Whether the side to move at ``node`` is the maximizer.
			depth: Remaining depth; if not specified - uses ``settings.AI_MAX_DEPTH``.

		Returns:
			Best score, best child move, and visit count for this search.
		"""
		# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
		pass


class MiniMax(SearchAlgoBase):
	"""Full-width minimax to fixed depth (no alpha-beta pruning).

	Visits every branch within the depth limit. ``compute`` is timed when the
	``measure_time`` decorator is active.
	"""

	# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
	@measure_time("MiniMax compute", callback=TimeStorage().add_time)
	def compute(
		self,
		node: Node,
		is_maximizing: bool,
		depth: int = settings.AI_MAX_DEPTH,
	) -> SearchResult:
		"""Minimax from ``node``; delegates to ``_search``.

		Args:
			node: Position to move from.
			is_maximizing: Max or min at this ply.
			depth: Remaining plies; not specified → ``AI_MAX_DEPTH``.

		Returns:
			Best value, chosen move, and subtree visit count.

		Raises:
			ValueError: Non-terminal ``node`` with empty ``children`` or leaf/terminal ``node`` value not precomputed.
		"""
		# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
		return self._search(node, is_maximizing, depth)

	def _search(
		self,
		node: Node,
		is_maximizing: bool,
		depth: int = settings.AI_MAX_DEPTH,
	) -> SearchResult:
		if depth <= 0 or node.state.terminal:
			if node.value is None:
				raise ValueError("Leaf node value was not precomputed")

			return SearchResult(node.value, None, 1)

		if not node.children:
			raise ValueError(
				"Non-terminal node has no children — tree not built deeply enough"
			)

		best_move: Move | None = None
		visited_nodes = 1

		best_eval = -math.inf if is_maximizing else math.inf
		compare = operator.gt if is_maximizing else operator.lt

		for move, child in node.children.items():
			child_result = self._search(child, not is_maximizing, depth - 1)
			visited_nodes += child_result.visited_nodes

			if compare(child_result.score, best_eval):
				best_eval = child_result.score
				best_move = move

		return SearchResult(best_eval, best_move, visited_nodes)


class AlphaBeta(SearchAlgoBase):
	"""Minimax with alpha-beta pruning (same move choice as minimax, fewer nodes).

	``compute`` is timed when the ``measure_time`` decorator is active.
	"""

	# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6

	@measure_time("AlphaBeta compute", callback=TimeStorage().add_time)
	def compute(
		self,
		node: Node,
		is_maximizing: bool,
		depth: int = settings.AI_MAX_DEPTH,
	) -> SearchResult:
		"""Alpha-beta from ``node`` with initial ``(-inf, +inf)`` window.

		Args:
			node: Root of the search.
			is_maximizing: Max or min at this ply.
			depth: Remaining plies; not specified → ``AI_MAX_DEPTH``.

		Returns:
			Best value, best move, and number of nodes visited in this search.
		"""
		# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
		return self._search(node, is_maximizing, depth, -math.inf, math.inf)

	def _search(
		self,
		node: Node,
		is_maximizing: bool,
		depth: int,
		alpha: float,
		beta: float,
	) -> SearchResult:
		"""Recursively search the game tree with alpha-beta pruning.

		Prunes branches where the current node's value cannot improve the
		outcome for the player making the decision higher up the tree:
		- Alpha cutoff: maximizing player already has a better option elsewhere.
		- Beta cutoff: minimizing player already has a better option elsewhere.

		Args:
			node: The current game tree node.
			is_maximizing: True if the current player is maximizing.
			depth: Remaining search depth.
			alpha: Best score the maximizing player can guarantee so far.
			beta: Best score the minimizing player can guarantee so far.

		Returns:
			A SearchResult with the best score, the best move, and the total
			number of nodes visited.

		Raises:
			ValueError: If a non-terminal node has no children (tree not built
				deeply enough) or leaf/terminal node value not precomputed
		"""
		# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6

		if depth <= 0 or node.state.terminal:
			if node.value is None:
				raise ValueError("Leaf node value was not precomputed")

			return SearchResult(node.value, None, 1)

		if not node.children:
			raise ValueError(
				"Non-terminal node has no children — tree not built deeply enough"
			)

		best_move: Move | None = None
		visited_nodes = 1

		best_eval = -math.inf if is_maximizing else math.inf
		compare = operator.gt if is_maximizing else operator.lt

		for move, child in node.children.items():
			child_result = self._search(
				child, not is_maximizing, depth - 1, alpha, beta
			)
			visited_nodes += child_result.visited_nodes

			if compare(child_result.score, best_eval):
				best_eval = child_result.score
				best_move = move

			if is_maximizing:
				alpha = max(alpha, best_eval)
			else:
				beta = min(beta, best_eval)

			if beta <= alpha:
				break

		return SearchResult(best_eval, best_move, visited_nodes)
