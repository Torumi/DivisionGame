"""division_game.models.game_tree.game_tree

Game tree construction and incremental expansion.

This module contains `GameTree`, responsible for building a tree of `Node`
objects up to a fixed depth. The tree is designed to be *incrementally*
expanded:

- `build_tree()` expands the current root node down to `_max_depth`.
- After a player makes a move, `apply_move()` re-roots the tree at the chosen
  child node and calls `build_tree()` again.

Because nodes cache their `children`, already-built subtrees are reused and only
missing parts are generated.

Optionally, a callback can be provided to observe nodes as they are created.
The `on_node_expand` hook is invoked for the root node (depth 0) and for each
newly created child node during expansion, enabling external layers (e.g.,
heuristic evaluation, logging, statistics collection) to attach data without
changing the tree-building logic.
"""
# AI generated and human reviewed docstring. ChatGPT, 2026, GPT-5.2

from __future__ import annotations

from typing import TYPE_CHECKING, Literal

from division_game import settings
from division_game.domain import GameRules, Move, State
from division_game.models.game_tree.node import Node

if TYPE_CHECKING:
	from collections.abc import Callable

	from _typeshed import SupportsWrite


class GameTree:
	"""A lazily-expanded game tree.

	Parameters
	----------
	first_player_idx:
		Index of the player who is to move at the root of the tree.
		Expected values are 0 or 1.

	initial_number:
		Starting number chosen by the player.

	on_node_expand:
		Optional callback invoked when a node becomes available to external
		observers.

		The callback is called as `on_node_expand(node, first_player_idx, depth)`
		where:
		- `node` is the `Node` instance being reported (root or a newly created child),
		- `first_player_idx` is the player index at the current root (0 or 1),
		- `depth` is the node depth from the current root (root has depth 0).

		This can be used to compute and store heuristic values (e.g., in `node.value`),
		gather diagnostics, or maintain caches in a separate AI/controller layer.

	Raises
	------
	ValueError
		If the given player index is neither 0 nor 1, or if the given number reaches
		settings.MIN_NUMBER_VALUE limit.
	"""

	# AI generated and human reviewed docstring. ChatGPT, 2026, GPT-5.2

	root: Node
	first_player_idx: Literal[0, 1]
	_max_depth: int | None

	def __init__(
		self,
		first_player_idx: Literal[0, 1],
		initial_number: int,
		on_node_expand: Callable[[Node, Literal[0, 1], int], None]
		| None = None,
	):
		if first_player_idx not in (0, 1):
			raise ValueError(
				f"Player index {first_player_idx} not allowed - use 0 or 1."
			)

		if initial_number <= settings.NUMBER_MIN_VALUE:
			raise ValueError(
				f"Number reached minimum limit already: {settings.NUMBER_MIN_VALUE}"
			)

		self.first_player_idx = first_player_idx
		self._max_depth = settings.AI_MAX_DEPTH
		self.root = Node(state=State.initial(initial_number))

		if on_node_expand is not None:
			on_node_expand(self.root, self.first_player_idx, 0)

		self._build_tree(on_node_expand)

	@classmethod
	def from_state(
		cls,
		first_player_idx: Literal[0, 1],
		state: State,
		on_node_expand: Callable[[Node, Literal[0, 1], int], None]
		| None = None,
	) -> GameTree:
		"""Build a complete game tree from a given state.

		Constructs a GameTree by expanding nodes up to settings.AI_MAX_DEPTH,
		starting from the provided state as the root.

		Args:
			first_player_idx: Index of the player who moves first (0 or 1).
			state: The game state to use as the root of the tree.
			on_node_expand: Optional callback invoked each time a node is created,
				receiving the node, the current player's index, and the current
				depth. Useful for progress tracking or visualization.

		Returns:
			A fully built GameTree rooted at the given state.

		Raises:
			ValueError: If first_player_idx is not 0 or 1.
		"""
		# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
		if first_player_idx not in (0, 1):
			raise ValueError(
				f"Player index {first_player_idx} not allowed - use 0 or 1."
			)
		self = cls.__new__(cls)
		self.first_player_idx = first_player_idx
		self._max_depth = settings.AI_MAX_DEPTH
		self.root = Node(state=state)
		if on_node_expand is not None:
			on_node_expand(self.root, self.first_player_idx, 0)
		self._build_tree(on_node_expand)
		return self

	def apply_move(
		self,
		move: Move,
		on_node_expand: Callable[[Node, Literal[0, 1], int], None]
		| None = None,
	) -> None:
		"""Re-root the tree at the child produced by `move` and expand again.

		This is intended to be called after a real move is made in the game.
		The method reuses already-built nodes, so only missing parts of the new
		root's subtree will be generated.

		Parameters
		----------
		move:
			The move taken from the current root.

		on_node_expand:
			Optional callback with the same semantics as in `__init__`.
			When provided, it will be invoked for nodes created while expanding
			the new root's subtree.

		Raises
		------
		KeyError
			If the requested move is not available from the current root. This
			typically means the root has not been expanded yet, or the move is
			illegal in the current state.
		"""
		# AI generated and human reviewed docstring. ChatGPT, 2026, GPT-5.2

		if move not in self.root.children:
			raise KeyError(
				f"The move {move} has not been precomputed from the root node."
			)

		self.root = self.root.children[move]
		self.first_player_idx ^= 1

		self._build_tree(on_node_expand)

	def _build_tree(
		self,
		on_node_expand: Callable[[Node, Literal[0, 1], int], None]
		| None = None,
	) -> None:
		"""Expand the current root down to the configured maximum depth.

		Parameters
		----------
		on_node_expand:
			Optional callback invoked for each newly created child node during
			expansion (and for the root node in constructor).
		"""
		# AI generated and human reviewed docstring. ChatGPT, 2026, GPT-5.2

		self.__build_recursive(self.root, on_node_expand=on_node_expand)

	def __build_recursive(
		self,
		node: Node,
		depth: int = 0,
		on_node_expand: Callable[[Node, Literal[0, 1], int], None]
		| None = None,
	) -> None:
		"""Recursively expand a subtree.

		This method lazily generates `node.children` (only once per node) and
		then recursively expands children until `_max_depth` is reached.

		Parameters
		----------
		node:
			Node to expand.

		depth:
			Current depth from the tree root.

		on_node_expand:
			Optional callback invoked for each newly created child node at
			`depth + 1` during expansion.
		"""
		# AI generated and human reviewed docstring. ChatGPT, 2026, GPT-5.2

		if (
			self._max_depth is not None and depth >= self._max_depth
		) or node.state.terminal:
			return

		children = node.children

		if len(children) == 0:
			possible_moves = GameRules.get_possible_moves(node.state)

			for move in possible_moves:
				player_idx = (self.first_player_idx + depth) % 2
				state = GameRules.apply_move(node.state, move, player_idx)

				children[move] = Node(
					state=state,
				)

				if on_node_expand is not None:
					on_node_expand(
						children[move], self.first_player_idx, depth + 1
					)

			node.children = children

		for child in children.values():
			if not child.state.terminal:
				self.__build_recursive(child, depth + 1, on_node_expand)

	def debug_print_tree(
		self,
		max_depth: int | None = None,
		file: SupportsWrite[str] | None = None,
	) -> None:
		"""Pretty-print the current tree structure to the terminal for debugging.

		Parameters
		----------
		max_depth:
			Optional maximum depth to print. If `None`, prints the entire
			currently built subtree from the root.
		file:
			Optional file-like object to write to. If `None`, writes to stdout.
		"""

		# prefix components:
		space = "    "
		branch = "│   "
		# pointers:
		tee = "├── "
		last = "└── "

		def format_node(node: Node) -> str:
			state = node.state
			return (
				f"number={state.number}, "
				f"score={state.player_score}, "
				f"bank={state.bank_score}, "
				f"deadlock={state.was_deadlock}, "
				f"terminal={state.terminal}"
			)

		def _print(node: Node, depth: int = 1, prefix: str = "") -> None:
			if max_depth is not None and depth > max_depth:
				return

			contents = node.children
			# contents each get pointers that are ├── with a final └── :
			pointers = [tee] * (len(contents) - 1) + [last]
			for pointer, (move, child) in zip(
				pointers, contents.items(), strict=False
			):
				move_part = f"[{move.name}] " if move is not None else ""
				print(
					prefix + pointer + move_part + format_node(child),
					file=file,
				)
				if len(child.children) != 0:  # extend the prefix and recurse:
					extension = branch if pointer == tee else space
					# i.e. space because last, └── , above so no more |
					_print(child, depth + 1, prefix=prefix + extension)

		print("\n=== GAME TREE DEBUG PRINT ===", file=file)
		print("Max depth: ", max_depth, "\n", file=file)
		print(format_node(self.root), file=file)
		_print(self.root)
		print("=== END TREE ===\n", file=file)


if __name__ == "__main__":
	with open("test_game_tree.txt", "w", encoding="utf8") as f:
		GameTree(
			first_player_idx=0, initial_number=2_342_604
		).debug_print_tree(file=f)
