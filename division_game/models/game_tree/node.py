"""division_game.models.game_tree.node

Tree node used by minimax / alpha-beta search.

A `Node` wraps a `State` and stores links to children that result from applying
legal moves. Children are stored in a dict keyed by `Move` so the tree can be
re-rooted efficiently after a player makes a move.
"""
# AI generated and human reviewed docstring. ChatGPT, 2026, GPT-5.2

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
	from division_game.models.game_tree.move import Move
	from division_game.models.game_tree.state import State


@dataclass
class Node:
	"""A node in the game tree.

	Parameters
	----------
	state:
		The immutable game state represented by this node.

	value:
		Optional numeric evaluation of the node (e.g., heuristic score).
		This can be filled by minimax/alpha-beta.

	children:
		Mapping from a `Move` to the resulting child `Node`.
		This is filled lazily by `GameTree.build_tree()`.

	was_deadlock:
		Indicates whether this node was produced from a deadlock
		resolution step.

	terminal:
		Whether this node represents an end-of-game state.
	"""

	# AI generated and human reviewed docstring. ChatGPT, 2026, GPT-5.2

	state: State
	value: float | None = None
	children: dict[Move, Node] = field(default_factory=dict)
	was_deadlock: bool = False
	terminal: bool = False
