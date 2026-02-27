"""division_game.models.game_tree.game_tree

Game tree construction and incremental expansion.

This module contains `GameTree`, responsible for building a tree of `Node`
objects up to a fixed depth. The tree is designed to be *incrementally*
expanded:

- `build_tree()` expands the current root node down to `max_depth`.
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
# AI generated and human reviewed docstring.

from collections.abc import Callable
from typing import Literal

from division_game import settings
from division_game.models.game_tree.move import Move
from division_game.models.game_tree.node import Node
from division_game.models.game_tree.state import State


class GameTree:
	"""A lazily-expanded game tree.

	Parameters
	----------
	first_player_index:
		Index of the player who is to move at the root of the tree.
		Expected values are 0 or 1.

	max_depth:
		Maximum depth to build.
		If `None`, the tree is expanded until terminal states (can be large).

	initial_number:
		Starting number chosen by the human player.

	on_node_expand:
		Optional callback invoked when a node becomes available to external
		observers.

		The callback is called as `on_node_expand(node, first_player_index, depth)`
		where:
		- `node` is the `Node` instance being reported (root or a newly created child),
		- `first_player_index` is the player index at the current root (0 or 1),
		- `depth` is the node depth from the current root (root has depth 0).

		This can be used to compute and store heuristic values (e.g., in `node.value`),
		gather diagnostics, or maintain caches in a separate AI/controller layer.
	"""

	# AI generated and human reviewed docstring.

	root: Node
	first_player_index: Literal[0, 1]
	_max_depth: int | None

	def __init__(
		self,
		first_player_index: Literal[0, 1],
		max_depth: int | None,
		initial_number: int,
		on_node_expand: Callable[[Node, Literal[0, 1], int], None]
		| None = None,
	):
		self.first_player_index = first_player_index
		self._max_depth = max_depth
		self.root = Node(state=State.initial(initial_number))

		if on_node_expand is not None:
			on_node_expand(self.root, self.first_player_index, 0)

		self._build_tree(on_node_expand)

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
		# AI generated and human reviewed docstring.

		if move not in self.root.children:
			raise KeyError(
				f"The move {move} has not been precomputed from the root node."
			)

		self.root = self.root.children[move]
		self.first_player_index ^= 1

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
		# AI generated and human reviewed docstring

		if (
			self._max_depth is not None and self._max_depth <= 0
		) or self.root.terminal:
			return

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
		then recursively expands children until `max_depth` is reached.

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
		# AI generated and human reviewed docstring.

		if self._max_depth is not None and depth >= self._max_depth:
			return

		def _get_possible_moves(number: int) -> list[Move]:
			return [
				Move(f) for f in settings.ALLOWED_FACTORS if number % f == 0
			]

		children = node.children

		if len(children) == 0:
			possible_moves = _get_possible_moves(node.state.number)

			for move in possible_moves:
				# Who makes the move at this depth (root player depends on
				# `first_player_index`).
				# AI generated and human reviewed comment.
				player_index = (self.first_player_index + depth) % 2

				num = node.state.number // move.value
				player_score = list(node.state.player_score)
				bank_score = node.state.bank_score

				was_deadlock = (
					len(_get_possible_moves(num)) == 0
					and num > settings.NUMBER_MIN_VALUE
				)
				terminal = False

				if was_deadlock:
					# Deadlock resolution: nearest multiple of 12, bank -1.
					# AI generated and human reviewed comment.
					num = int(12 * (round(num / 12) or 1))
					bank_score -= 1
				else:
					# Player score update.
					# AI generated and human reviewed comment.
					if num % 2 == 0:
						player_score[player_index] -= 1
					else:
						player_score[player_index] += 1

					# Bank update.
					# AI generated and human reviewed comment.
					if num % 5 == 0:
						bank_score += 1

				# Terminal rule.
				# AI generated and human reviewed comment.
				if num <= settings.NUMBER_MIN_VALUE:
					player_score[player_index] += bank_score
					bank_score = 0
					terminal = True

				children[move] = Node(
					state=State(
						number=num,
						player_score=tuple(player_score),
						bank_score=bank_score,
					),
					was_deadlock=was_deadlock,
					terminal=terminal,
				)

				if on_node_expand is not None:
					on_node_expand(
						children[move], self.first_player_index, depth + 1
					)

			node.children = children

		for child in children.values():
			if not child.terminal:
				self.__build_recursive(child, depth + 1, on_node_expand)

	# AI generated and human reviewed method.
	def debug_print_tree(self, max_depth: int | None = None) -> None:
		"""Pretty-print the current tree structure to the terminal for debugging.

		Parameters
		----------
		max_depth:
			Optional maximum depth to print. If `None`, prints the entire
			currently built subtree from the root.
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
				f"deadlock={node.was_deadlock}, "
				f"terminal={node.terminal}"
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
				print(prefix + pointer + move_part + format_node(child))
				if len(child.children) != 0:  # extend the prefix and recurse:
					extension = branch if pointer == tee else space
					# i.e. space because last, └── , above so no more |
					_print(child, depth + 1, prefix=prefix + extension)

		print("\n=== GAME TREE DEBUG PRINT ===")
		print("Max depth: ", max_depth, "\n")
		print(format_node(self.root))
		_print(self.root)
		print("=== END TREE ===\n")


if __name__ == "__main__":
	GameTree(
		first_player_index=0, max_depth=None, initial_number=120
	).debug_print_tree(max_depth=3)
