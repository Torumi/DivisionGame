"""division_game.ai.ai

Search-related shared types and heuristic evaluation for the division game.

Provides ``SearchResult`` and ``evaluate(node, max_player_idx)``.
Heuristic values are intended to be computed during game-tree expansion and
stored in ``node.value`` before minimax/alpha-beta search runs.
"""

# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from division_game import settings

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


def evaluate(node: Node, max_player_idx: int) -> float:
	"""Static evaluation at a search frontier (depth limit or terminal).

	Terminal: weighted score difference. Non-terminal cutoff: same difference
	plus bank contribution (see settings).

	Args:
		node: Node whose ``state`` is scored.

	Returns:
		Utility for ``max_player_idx``; positive favors them, negative the opponent.
		Equal scores at a terminal give ``0.0``.
	"""
	# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
	min_player_idx = 1 - max_player_idx
	score_diff = (
		node.state.player_score[max_player_idx]
		- node.state.player_score[min_player_idx]
	)
	if node.state.terminal:
		return float(score_diff * settings.HEURISTIC_WIN_MULTIPLIER)

	return float(
		score_diff
		+ (node.state.bank_score * settings.HEURISTIC_BANK_MULTIPLIER)
	)
