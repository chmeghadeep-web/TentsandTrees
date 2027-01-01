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
