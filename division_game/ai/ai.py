"""division_game.models.game_tree.ai

Artificial Intelligence search algorithms and evaluation heuristics.

This module provides the evaluation function, minimax, and alpha-beta
pruning algorithms to determine the best move for the AI player.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from division_game.models.game_tree.move import Move
    from division_game.models.game_tree.node import Node


def evaluate(node: Node, max_player_idx: int) -> float:
    """Evaluate the given node from the perspective of the maximizing player.

    Parameters
    ----------
    node:
        The node to evaluate.
    max_player_idx:
        The index of the player whose score is being maximized (0 or 1).

    Returns
    -------
    float
        The heuristic value of the node. Positive values favor the AI,
        negative values favor the human opponent.
    """
    min_player_idx = 1 - max_player_idx
    score_diff = (
        node.state.player_score[max_player_idx]
        - node.state.player_score[min_player_idx]
    )

    if node.terminal:
        if score_diff > 0:
            return float(score_diff * 1000)
        if score_diff < 0:
            return float(score_diff * 1000)
        return 0.0

    return float(score_diff + (node.state.bank_score * 0.5))


def minimax(
    node: Node,
    depth: int,
    is_maximizing: bool,
    max_player_idx: int,
) -> tuple[float, Move | None, int]:
    """Perform a standard minimax search to find the best move.

    Parameters
    ----------
    node:
        The current game tree node.
    depth:
        The remaining search depth.
    is_maximizing:
        True if the current turn belongs to the maximizing player.
    max_player_idx:
        The index of the AI player.

    Returns
    -------
    tuple[float, Move | None, int]
        A tuple containing the best evaluation score, the best move to achieve it,
        and the total number of nodes visited during the search.
    """
    if depth == 0 or node.terminal or not node.children:
        return evaluate(node, max_player_idx), None, 1

    best_move: Move | None = None
    visited_nodes = 1

    if is_maximizing:
        max_eval = -math.inf
        for move, child in node.children.items():
            eval_score, _, child_visited = minimax(
                child, depth - 1, False, max_player_idx
            )
            visited_nodes += child_visited

            if eval_score > max_eval:
                max_eval = eval_score
                best_move = move

        node.value = max_eval
        return max_eval, best_move, visited_nodes

    min_eval = math.inf
    for move, child in node.children.items():
        eval_score, _, child_visited = minimax(
            child, depth - 1, True, max_player_idx
        )
        visited_nodes += child_visited

        if eval_score < min_eval:
            min_eval = eval_score
            best_move = move

    node.value = min_eval
    return min_eval, best_move, visited_nodes


def alphabeta(  # noqa: PLR0913
    node: Node,
    depth: int,
    alpha: float,
    beta: float,
    is_maximizing: bool,
    max_player_idx: int,
) -> tuple[float, Move | None, int]:
    """Perform an alpha-beta pruning search to find the best move efficiently.

    Parameters
    ----------
    node:
        The current game tree node.
    depth:
        The remaining search depth.
    alpha:
        The best already explored option along the path to the root for the maximizer.
    beta:
        The best already explored option along the path to the root for the minimizer.
    is_maximizing:
        True if the current turn belongs to the maximizing player.
    max_player_idx:
        The index of the AI player.

    Returns
    -------
    tuple[float, Move | None, int]
        A tuple containing the best evaluation score, the best move, and the total
        number of nodes visited (which should be fewer than standard minimax).
    """
    if depth == 0 or node.terminal or not node.children:
        return evaluate(node, max_player_idx), None, 1

    best_move: Move | None = None
    visited_nodes = 1

    if is_maximizing:
        max_eval = -math.inf
        for move, child in node.children.items():
            eval_score, _, child_visited = alphabeta(
                child, depth - 1, alpha, beta, False, max_player_idx
            )
            visited_nodes += child_visited

            if eval_score > max_eval:
                max_eval = eval_score
                best_move = move

            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break

        node.value = max_eval
        return max_eval, best_move, visited_nodes

    min_eval = math.inf
    for move, child in node.children.items():
        eval_score, _, child_visited = alphabeta(
            child, depth - 1, alpha, beta, True, max_player_idx
        )
        visited_nodes += child_visited

        if eval_score < min_eval:
            min_eval = eval_score
            best_move = move

        beta = min(beta, eval_score)
        if beta <= alpha:
            break

    node.value = min_eval
    return min_eval, best_move, visited_nodes
