import random
import time
from config import (
    GRID_SIZE, INITIAL_AP, EMPTY, RIVER, ROCK, TREE, TENT_SCOUT, TENT_BASE
)
from algorithms import UnionFind


class GameState:
    def __init__(self, vs_ai=True):
        self.vs_ai = vs_ai
        self.grid = [[EMPTY for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.tree_weights = {}
        self.tents = {}
        self.locked_trees = set()

        self.row_targets = [0] * GRID_SIZE
        self.col_targets = [0] * GRID_SIZE

        self.turn = 1
        self.ap = {1: INITIAL_AP, 2: INITIAL_AP}
        self.greedy_score = {1: 0, 2: 0}
        self.selected_tent_type = TENT_SCOUT
        self.turn_start_time = time.time()
        self.game_over = False
        self.winner_text = ""

        self._generate_board()

    def _generate_board(self):
        r, c = random.randint(1, GRID_SIZE - 2), 0
        while c < GRID_SIZE:
            self.grid[r][c] = RIVER
            r = max(0, min(GRID_SIZE - 1, r + random.choice([-1, 0, 1])))
            c += 1

        rocks_placed = 0
        while rocks_placed < 5:
            rr, cc = random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1)
            if self.grid[rr][cc] == EMPTY:
                self.grid[rr][cc] = ROCK
                rocks_placed += 1

        trees_placed = 0
        while trees_placed < 11:
            rr, cc = random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1)
            if self.grid[rr][cc] == EMPTY:
                self.grid[rr][cc] = TREE
                self.tree_weights[(rr, cc)] = random.choices([1, 2, 3], weights=[4, 3, 2])[0]
                trees_placed += 1

        for i in range(GRID_SIZE):
            self.row_targets[i] = random.randint(3, 6)
            self.col_targets[i] = random.randint(3, 6)

    def get_adjacent_trees(self, r, c):
        adj = []
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                if self.grid[nr][nc] == TREE and (nr, nc) not in self.locked_trees:
                    adj.append((nr, nc))
        return adj

    def is_adjacent_to_river(self, r, c):
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and self.grid[nr][nc] == RIVER:
                return True
        return False

    def is_valid_move(self, r, c, player, tent_type):
        cost = 2 if tent_type == TENT_SCOUT else 4
        if self.ap[player] < cost:
            return False
        if self.grid[r][c] != EMPTY or (r, c) in self.tents:
            return False

        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if (r + dr, c + dc) in self.tents:
                    return False

        if not self.get_adjacent_trees(r, c):
            return False

        return True

    def get_all_valid_moves(self, player):
        moves = []
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                for t_type in [TENT_SCOUT, TENT_BASE]:
                    if self.is_valid_move(r, c, player, t_type):
                        moves.append((r, c, t_type))
        return moves

    def calculate_move_points(self, r, c, tent_type):
        adj_trees = self.get_adjacent_trees(r, c)
        if not adj_trees:
            return 0
        base_weight = max(self.tree_weights[t] for t in adj_trees)
        multiplier = 1 if tent_type == TENT_SCOUT else 2
        river_bonus = 2 if self.is_adjacent_to_river(r, c) else 0
        return (base_weight * multiplier) + river_bonus

    def apply_move_single_player(self, r, c, player, tent_type):
        """Places a tent without switching turns (used by Branch & Bound simulation)."""
        cost = 2 if tent_type == TENT_SCOUT else 4
        pts = self.calculate_move_points(r, c, tent_type)

        adj_trees = self.get_adjacent_trees(r, c)
        if tent_type == TENT_BASE and adj_trees:
            best_tree = max(adj_trees, key=lambda t: self.tree_weights[t])
            self.locked_trees.add(best_tree)

        self.tents[(r, c)] = (player, tent_type)
        self.ap[player] -= cost
        self.greedy_score[player] += pts

    def apply_move(self, r, c, player, tent_type):
        self.apply_move_single_player(r, c, player, tent_type)
        self.switch_turn()

    def switch_turn(self):
        self.turn = 2 if self.turn == 1 else 1
        self.turn_start_time = time.time()

        p1_moves = self.get_all_valid_moves(1)
        p2_moves = self.get_all_valid_moves(2)

        if not p1_moves and not p2_moves:
            self.finalize_game()
        elif self.turn == 1 and not p1_moves:
            self.turn = 2
        elif self.turn == 2 and not p2_moves:
            self.turn = 1

    def get_row_col_sums(self, player):
        r_sums = [0] * GRID_SIZE
        c_sums = [0] * GRID_SIZE
        for (r, c), (p, t_type) in self.tents.items():
            if p == player:
                val = 2 if t_type == TENT_BASE else 1
                r_sums[r] += val
                c_sums[c] += val
        return r_sums, c_sums

    def compute_total_score(self, player):
        total = self.greedy_score[player]

        r_sums, c_sums = self.get_row_col_sums(player)
        for i in range(GRID_SIZE):
            if r_sums[i] == self.row_targets[i]:
                total += 4
            if c_sums[i] == self.col_targets[i]:
                total += 4

        player_cells = [pos for pos, (p, _) in self.tents.items() if p == player]
        if player_cells:
            dsu = UnionFind(player_cells)
            for (r1, c1) in player_cells:
                for (r2, c2) in player_cells:
                    if abs(r1 - r2) + abs(c1 - c2) <= 2:
                        dsu.union((r1, c1), (r2, c2))
            total += dsu.max_component_size() * 2

        return total

    def finalize_game(self):
        self.game_over = True
        s1 = self.compute_total_score(1)
        s2 = self.compute_total_score(2)
        if s1 > s2:
            self.winner_text = f"PLAYER 1 WINS! ({s1} vs {s2})"
        elif s2 > s1:
            name = "AI AGENT" if self.vs_ai else "PLAYER 2"
            self.winner_text = f"{name} WINS! ({s2} vs {s1})"
        else:
            self.winner_text = f"TIE GAME! ({s1} - {s2})"

    def clone(self):
        copy_state = GameState.__new__(GameState)
        copy_state.vs_ai = self.vs_ai
        copy_state.grid = self.grid
        copy_state.tree_weights = self.tree_weights
        copy_state.tents = dict(self.tents)
        copy_state.locked_trees = set(self.locked_trees)
        copy_state.row_targets = self.row_targets
        copy_state.col_targets = self.col_targets
        copy_state.turn = self.turn
        copy_state.ap = dict(self.ap)
        copy_state.greedy_score = dict(self.greedy_score)
        copy_state.game_over = self.game_over
        return copy_state
