"""division_game.ai.ai

Search algorithms and evaluation heuristics for the division game.

Provides ``SearchAlgoBase.evaluate`` (terminal and depth-cutoff scoring),
``MiniMax``, and ``AlphaBeta`` implementations. ``compute`` expects a
``Node`` whose children are already built (e.g. by ``GameTree``). Optional
timing of ``compute`` is recorded via ``measure_time`` / ``TimeStorage``.
"""

# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
from __future__ import annotations

import math
import operator
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal

from division_game import settings
from division_game.libs.time_storage import TimeStorage
from division_game.libs.utils import measure_time

if TYPE_CHECKING:
	from division_game.domain import Move
	from division_game.models.game_tree import Node


@dataclass(frozen=True)
class SearchResult:
	"""Outcome of a ``compute`` call from a single position.

	Attributes:
		score: Best achievable score from the maximizing player's perspective.
		move: Best move from this node, or None if the node is terminal or at
			depth cutoff (no outgoing choice in the search sense).
		visited_nodes: Nodes counted in this subtree (including the starting node).
	"""

	# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6

	score: float
	move: Move | None
	visited_nodes: int


class SearchAlgoBase(ABC):
	"""Abstract base for minimax-style search on a built game tree.

	Subclasses implement ``compute``; ``evaluate`` scores leaf/cutoff positions.
	``nodes_evaluated`` increments on each ``evaluate`` call (heuristic or terminal).

	Attributes:
		max_player_idx: Player index (0 or 1) whose score is maximized.
		nodes_evaluated: Count of ``evaluate`` invocations for this instance.
	"""

	# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6

	def __init__(self, max_player_idx: Literal[0, 1]) -> None:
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
		self.nodes_evaluated = 0
		self.max_player_idx = max_player_idx

	def evaluate(self, node: Node) -> float:
		"""Static evaluation at a search frontier (depth limit or terminal).

		Terminal: weighted score difference. Non-terminal cutoff: same difference
		plus bank contribution (see settings). Increments ``nodes_evaluated``.

		Args:
			node: Node whose ``state`` is scored.

		Returns:
			Utility for ``max_player_idx``; positive favors them, negative the opponent.
			Equal scores at a terminal give ``0.0``.
		"""
		# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
		min_player_idx = 1 - self.max_player_idx
		score_diff = (
			node.state.player_score[self.max_player_idx]
			- node.state.player_score[min_player_idx]
		)
		self.nodes_evaluated += 1
		if node.state.terminal:
			return float(score_diff * settings.HEURISTIC_WIN_MULTIPLIER)

		return float(
			score_diff
			+ (node.state.bank_score * settings.HEURISTIC_BANK_MULTIPLIER)
		)

	@abstractmethod
	def compute(
		self, node: Node, is_maximizing: bool, depth: int | None = None
	) -> SearchResult:
		"""Search from ``node`` for ``depth`` plies; requires populated ``children``.

		Args:
			node: Root of the subtree to search.
			is_maximizing: Whether the side to move at ``node`` is the maximizer.
			depth: Remaining depth; ``None`` uses ``settings.AI_MAX_DEPTH``.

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
		self, node: Node, is_maximizing: bool, depth: int | None = None
	) -> SearchResult:
		"""Minimax from ``node``; delegates to ``_search``.

		Args:
			node: Position to move from.
			is_maximizing: Max or min at this ply.
			depth: Remaining plies; ``None`` → ``AI_MAX_DEPTH``.

		Returns:
			Best value, chosen move, and subtree visit count.

		Raises:
			ValueError: Non-terminal ``node`` with empty ``children``.
		"""
		# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
		return self._search(node, is_maximizing, depth)

	def _search(
		self, node: Node, is_maximizing: bool, depth: int | None = None
	) -> SearchResult:
		if depth is None:
			depth = settings.AI_MAX_DEPTH

		if depth <= 0 or node.state.terminal:
			return SearchResult(self.evaluate(node), None, 1)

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
		self, node: Node, is_maximizing: bool, depth: int | None = None
	) -> SearchResult:
		"""Alpha-beta from ``node`` with initial ``(-inf, +inf)`` window.

		Args:
			node: Root of the search.
			is_maximizing: Max or min at this ply.
			depth: Remaining plies; ``None`` → ``AI_MAX_DEPTH``.

		Returns:
			Best value, best move, and number of nodes visited in this search.
		"""
		# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
		if depth is None:
			depth = settings.AI_MAX_DEPTH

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
				deeply enough).
		"""
		# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6

		if depth <= 0 or node.state.terminal:
			return SearchResult(self.evaluate(node), None, 1)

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
