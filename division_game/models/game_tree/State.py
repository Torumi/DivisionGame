"""division_game.models.game_tree.State

A compact, immutable snapshot of the game at a particular point in time.

`State` is designed to be stored inside `Node` objects in the game tree.
During tree generation we treat states as immutable: instead of mutating an
existing state, a new `State` instance is created for each child node.
"""
# AI generated and human reviewed docstring.

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen = True)
class State:
    """A single game state.

    Attributes
    ----------
    number:
        The current number on the board.

    player_score:
        A pair `(p0, p1)` representing the players' scores.

    bank_score:
        The current score stored in the bank.
    """
    # AI generated and human reviewed docstring.

    number: int
    player_score: tuple[int, int]
    bank_score: int

    @classmethod
    def initial(cls, initial_number: int) -> "State":
        """Create the initial (start-of-game) state.

        Parameters
        ----------
        initial_number:
            The starting number chosen by the human player.

        Returns
        -------
        State
            A state with both players' scores set to 0 and the bank set to 0.
        """
        # AI generated and human reviewed docstring.
        
        return cls(
            number=initial_number,
            player_score=(0, 0),
            bank_score=0,
        )
