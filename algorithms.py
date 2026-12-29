import math
import time
from config import GRID_SIZE, EMPTY, TREE, TENT_SCOUT, TENT_BASE

# ALGORITHM 1: DISJOINT SET UNION (UNION-FIND)\

class UnionFind:
    def __init__(self, cells):
        self.parent = {c: c for c in cells}
        self.size = {c: 1 for c in cells}

    def find(self, i):
        if self.parent[i] != i:
            self.parent[i] = self.find(self.parent[i])
        return self.parent[i]

    def union(self, i, j):
        root_i = self.find(i)
        root_j = self.find(j)
        if root_i != root_j:
            if self.size[root_i] < self.size[root_j]:
                root_i, root_j = root_j, root_i
            self.parent[root_j] = root_i
            self.size[root_i] += self.size[root_j]

    def max_component_size(self):
        return max(self.size.values()) if self.size else 0

# ALGORITHM 2: BACKTRACKING WITH CONSTRAINT PROPAGATION

class BacktrackingSolver:
    """
    Uses recursive Backtracking with forward-checking constraint propagation
    to find a valid tent placement covering all unlocked trees without violating
    orthogonality, diagonal non-touching, or terrain constraints.
    """
    def __init__(self):
        self.recursive_calls = 0
        self.backtracks = 0
        self.last_runtime_ms = 0.0

    def solve_remaining_board(self, state, player):
        self.recursive_calls = 0
        self.backtracks = 0
        start_time = time.perf_counter()

        # Identify unlocked trees that do not yet have an adjacent tent
        unassigned_trees = []
        for (tr, tc) in state.tree_weights:
            if (tr, tc) in state.locked_trees:
                continue
            has_tent = False
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                if (tr + dr, tc + dc) in state.tents:
                    has_tent = True
                    break
            if not has_tent:
                unassigned_trees.append((tr, tc))

        # Sort trees by Minimum Remaining Values (MRV heuristic) for fast pruning
        unassigned_trees.sort(key=lambda t: len(self._get_candidate_cells(state, t, set())))

        solution = {}
        self._backtrack(state, unassigned_trees, 0, solution)

        self.last_runtime_ms = (time.perf_counter() - start_time) * 1000.0
        return solution

    def _get_candidate_cells(self, state, tree_pos, placed_tents):
        tr, tc = tree_pos
        candidates = []
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = tr + dr, tc + dc
            if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                if state.grid[nr][nc] == EMPTY and (nr, nc) not in state.tents and (nr, nc) not in placed_tents:
                    if not self._touches_any_tent(nr, nc, state.tents, placed_tents):
                        candidates.append((nr, nc))
        return candidates

    def _touches_any_tent(self, r, c, existing_tents, placed_tents):
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                pos = (r + dr, c + dc)
                if pos in existing_tents or pos in placed_tents:
                    return True
        return False

    def _backtrack(self, state, trees, idx, placed_tents):
        self.recursive_calls += 1
        if idx == len(trees):
            return True

        tree = trees[idx]
        candidates = self._get_candidate_cells(state, tree, placed_tents)

        # Forward Checking: If any future tree has 0 valid candidates left, prune immediately
        for cell in candidates:
            placed_tents[cell] = TENT_SCOUT
            future_feasible = True
            for f_idx in range(idx + 1, len(trees)):
                if not self._get_candidate_cells(state, trees[f_idx], placed_tents):
                    future_feasible = False
                    break

            if future_feasible and self._backtrack(state, trees, idx + 1, placed_tents):
                return True

            del placed_tents[cell]
            self.backtracks += 1

        return False
