"""division_game.ai.ai

Search algorithms and evaluation heuristics.

This module provides the evaluation function, minimax, and alpha-beta
pruning algorithms to determine the best move for a player.
"""

# AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
from __future__ import annotations

import math
import operator
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING

from division_game import settings

if TYPE_CHECKING:
    from division_game.domain import Move
    from division_game.models.game_tree import Node


@dataclass
class SearchResult:
    """Container for the result of a search algorithm computation.

    Attributes:
        score: The evaluated score from the maximizing player's perspective.
        move: The best move found, or None if at a terminal/leaf node.
        visited_nodes: Total number of nodes visited during the search.
    """

    # AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6

    score: float
    move: Move | None
    visited_nodes: int


class SearchAlgoBase(ABC):
    """Abstract base class for game tree search algorithms.

    Provides a common interface and shared evaluation logic for search
    algorithms (e.g. Minimax, Alpha-Beta pruning) used in the division game.

    Attributes:
        max_player_idx: Index (0 or 1) of the player being maximized.
    """

    # AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6

    def __init__(self, max_player_idx: int) -> None:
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

    def evaluate(self, node: Node) -> float:
        """Evaluate a node from the maximizing player's perspective.

        For terminal nodes, returns a weighted score difference to indicate
        a win or loss. For non-terminal nodes, combines the score difference
        with a weighted bank score as a heuristic estimate.

        Args:
            node: The game tree node to evaluate.

        Returns:
            A float representing the heuristic value of the node. Positive
            values favor the maximizing player; negative values favor the
            minimizing player. Returns 0.0 for a draw at a terminal node.
        """
        # AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
        min_player_idx = 1 - self.max_player_idx
        score_diff = (
            node.state.player_score[self.max_player_idx]
            - node.state.player_score[min_player_idx]
        )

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
        """Run the search algorithm from the given node.

        Args:
            node: The root node to search from.
            is_maximizing: True if the current player is maximizing, False otherwise.
            depth: Maximum search depth. Defaults to settings.AI_MAX_DEPTH if None.

        Returns:
            A SearchResult containing the best score, best move, and node count.
        """
        # AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
        pass


class MiniMax(SearchAlgoBase):
    """Minimax search algorithm for two-player zero-sum games.

    Exhaustively searches the game tree up to a given depth, alternating
    between maximizing and minimizing players at each level. No pruning is
    applied, so all nodes within the depth limit are visited.
    """

    # AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6

    def compute(
        self, node: Node, is_maximizing: bool, depth: int | None = None
    ) -> SearchResult:
        """Run the Minimax algorithm from the given node.

        Recursively evaluates all children up to `depth` levels deep,
        returning the move that leads to the best outcome for the current player.

        Args:
            node: The current game tree node.
            is_maximizing: True if the current player is maximizing.
            depth: Remaining search depth. Defaults to settings.AI_MAX_DEPTH if None.

        Returns:
            A SearchResult with the best score, the move leading to it, and
            the total number of nodes visited.

        Raises:
            ValueError: If a non-terminal node has no children (tree not built
                deeply enough).
        """
        # AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6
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
            child_result = self.compute(child, not is_maximizing, depth - 1)
            visited_nodes += child_result.visited_nodes

            if compare(child_result.score, best_eval):
                best_eval = child_result.score
                best_move = move

        return SearchResult(best_eval, best_move, visited_nodes)


class AlphaBeta(SearchAlgoBase):
    """Alpha-Beta pruning search algorithm for two-player zero-sum games.

    An optimized variant of Minimax that prunes branches which cannot
    influence the final decision, significantly reducing the number of
    nodes evaluated without affecting the result.
    """

    # AI generated and human reviewed docstring. Claude, 2026, Sonnet 4.6

    def compute(
        self, node: Node, is_maximizing: bool, depth: int | None = None
    ) -> SearchResult:
        """Run the Alpha-Beta search from the given node.

        Initializes alpha/beta bounds and delegates to the internal
        recursive search method.

        Args:
            node: The root node to search from.
            is_maximizing: True if the current player is maximizing.
            depth: Maximum search depth. Defaults to settings.AI_MAX_DEPTH if None.

        Returns:
            A SearchResult with the best score, the best move, and the total
            number of nodes visited.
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
