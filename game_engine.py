import random
from config import (
    GRID_SIZE,
    TREES,
    ROW_TARGETS,
    COL_TARGETS
)


class GameEngine:

    def __init__(self):

        self.grid_size = GRID_SIZE
        self.trees = set(TREES)
        self.tents = set()
        self.grass = set()

        self.row_targets = list(ROW_TARGETS)
        self.col_targets = list(COL_TARGETS)

        self.game_over = False

    # Check board boundaries
    def is_inside(self, r, c):

        return (
            0 <= r < self.grid_size
            and 0 <= c < self.grid_size
        )

    # Check whether two cells touch
    def tents_touch(self, p1, p2):

        return (
            abs(p1[0] - p2[0]) <= 1
            and abs(p1[1] - p2[1]) <= 1
        )

    # Check whether a tent is next to a tree
    def is_adjacent_to_tree(self, position):

        r, c = position

        for tree_r, tree_c in self.trees:

            if (
                abs(r - tree_r) + abs(c - tree_c) == 1
            ):
                return True

        return False

    # Check valid tent placement
    def is_valid_move(self, r, c):

        position = (r, c)

        if not self.is_inside(r, c):
            return False

        if position in self.trees:
            return False

        if position in self.grass:
            return False

        if position in self.tents:
            return False

        # Tent must be next to at least one tree
        if not self.is_adjacent_to_tree(position):
            return False

        # Tents cannot touch other tents
        for tent in self.tents:

            if self.tents_touch(position, tent):
                return False

        return True
