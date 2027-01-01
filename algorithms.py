from time import perf_counter
class BacktrackingSolver:
    def __init__(self):
        self.nodes = 0
        self.backtracks = 0
        self.execution_time = 0
    def solve(self, engine):
        start = perf_counter()
        self.nodes = 0
        self.backtracks = 0
        trees = set(engine.trees)
        candidates = {
            tree: engine.get_tree_candidates(tree)
            for tree in trees
        }
        # Most constrained tree first
        order = sorted(
            trees,
            key=lambda t: len(candidates[t])
        )
        tents = []
        rows = [0] * engine.grid_size
        cols = [0] * engine.grid_size
        def backtrack(index):
            self.nodes += 1
            if index == len(order):
                if rows == engine.row_targets and \
                   cols == engine.col_targets:
                    return list(tents)
                return None
            tree = order[index]
            for position in candidates[tree]:
                r, c = position
                if position in tents:
                    continue
                if position in engine.grass:
                    continue
                if rows[r] >= engine.row_targets[r]:
                    continue
                if cols[c] >= engine.col_targets[c]:
                    continue
                if any(engine.tents_touch(position, t) for t in tents):
                    continue
                tents.append(position)
                rows[r] += 1
                cols[c] += 1
                result = backtrack(index + 1)
                if result is not None:
                    return result
                tents.pop()
                rows[r] -= 1
                cols[c] -= 1
                self.backtracks += 1
            return None
        result = backtrack(0)
        self.execution_time = (perf_counter() - start) * 1000
        return result
class BranchAndBoundSolver:
    def __init__(self):
        self.nodes = 0
        self.pruned = 0
        self.execution_time = 0
        def solve(self, engine):
        start = perf_counter()
        self.nodes = 0
        self.pruned = 0
        trees = set(engine.trees)
        candidates = {
            tree: engine.get_tree_candidates(tree)
            for tree in trees
        }
        order = sorted(
            trees,
            key=lambda t: len(candidates[t])
        )
        tents = []
        rows = [0] * engine.grid_size
        cols = [0] * engine.grid_size
        def branch_bound(index):
            self.nodes += 1
            remaining = len(order) - index
            row_need = [engine.row_targets[i] - rows[i] for i in range(engine.grid_size)]
            col_need = [engine.col_targets[i] - cols[i] for i in range(engine.grid_size)]
            # Bound 1: No row or column can exceed its target
            if min(row_need + col_need) < 0:
                self.pruned += 1
                return None
            # Bound 2: Remaining tents must fill all quotas
            if sum(row_need) != remaining:
                self.pruned += 1
                return None
            if sum(col_need) != remaining:
                self.pruned += 1
                return None
