"""division_game.models.game_tree.GameTree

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

from typing import Literal

import settings
from Node import Node
from State import State
from Move import Move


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
        on_node_expand: callable[[Node, Literal[0, 1], int], None] | None = None
    ):
        self.first_player_index = first_player_index
        self._max_depth = max_depth
        self.root = Node(state = State.initial(initial_number))

        if on_node_expand is not None:
            on_node_expand(
                self.root,
                self.first_player_index,
                0
            )

        self._build_tree(on_node_expand)

    def apply_move(
        self,
        move: Move,
        on_node_expand: callable[[Node, Literal[0, 1], int], None] | None = None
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
        on_node_expand: callable[[Node, Literal[0, 1], int], None] | None = None
    ) -> None:
        """Expand the current root down to the configured maximum depth.

        Parameters
        ----------
        on_node_expand:
            Optional callback invoked for each newly created child node during
            expansion (and for the root node in constructor).
        """
        # AI generated and human reviewed docstring

        if (self._max_depth is not None and self._max_depth <= 0) \
            or self.root.terminal:
            return

        self.__build_recursive(self.root, on_node_expand)

    def __build_recursive(
        self,
        node: Node,
        depth: int = 0,
        on_node_expand: callable[[Node, Literal[0, 1], int], None] | None = None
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

        children = node.children

        if len(children) == 0:
            possible_factors = [
                f
                for f in settings.ALLOWED_FACTORS
                if node.state.number % f == 0
            ]

            for f in possible_factors:
                # Who makes the move at this depth (root player depends on
                # `first_player_index`).
                # AI generated and human reviewed comment.
                player_index = (self.first_player_index + depth) % 2

                num = int(node.state.number / f)
                player_score = list(node.state.player_score)
                bank_score = node.state.bank_score
                terminal = False
                move = Move(str(f))

                was_deadlock = all(
                    num % ff != 0
                    for ff in settings.ALLOWED_FACTORS
                )

                if was_deadlock:
                    # Deadlock resolution: nearest multiple of 12, bank -1.
                    # AI generated and human reviewed comment.
                    num = int(12 * round(num / 12))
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
                    state = State(
                        number = num,
                        player_score = tuple(player_score),
                        bank_score = bank_score,
                    ),
                    was_deadlock = was_deadlock,
                    terminal = terminal
                )

                if on_node_expand is not None:
                    on_node_expand(
                        children[move],
                        self.first_player_index,
                        depth + 1
                    )

            node.children = children

        for child in children.values():
            if not child.terminal:
                self.__build_recursive(child, depth + 1, on_node_expand)

    # AI generated and human reviewed method.
    def debug_print_tree(
        self,
        max_depth: int | None = None
    ) -> None:
        """Pretty-print the current tree structure to the terminal for debugging.

        Parameters
        ----------
        max_depth:
            Optional maximum depth to print. If `None`, prints the entire
            currently built subtree from the root.
        """
        def _print(node: Node, depth: int = 0, move: Move | None = None) -> None:
            if max_depth is not None and depth > max_depth:
                return

            indent = "    " * depth
            move_part = f"[{move.name}] " if move is not None else ""

            state = node.state
            print(
                f"{indent}{move_part}"
                f"number={state.number}, "
                f"score={state.player_score}, "
                f"bank={state.bank_score}, "
                f"terminal={node.terminal}, "
                f"deadlock={getattr(node, 'was_deadlock', False)}"
            )

            for child_move, child in node.children.items():
                _print(child, depth + 1, child_move)

        print("\n=== GAME TREE DEBUG PRINT ===")
        _print(self.root, 0)
        print("=== END TREE ===\n")
