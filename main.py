import tkinter as tk
from tkinter import messagebox

from config import (
    GRID_SIZE,
    CELL_SIZE,
    BOARD_X,
    BOARD_Y,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    TREES,
    ROW_TARGETS,
    COL_TARGETS,
    BACKGROUND,
    GRID_COLOR,
    TREE_CELL,
    TREE_COLOR,
    TENT_COLOR,
    GRASS_COLOR
)

from game_engine import GameEngine

from algorithms import (
    BacktrackingSolver,
    BranchAndBoundSolver
)


class TentsGame:

    def __init__(self, root):

        self.root = root

        self.root.title("Tents")

        self.root.resizable(False, False)

        self.engine = GameEngine()

        self.bt_solver = BacktrackingSolver()

        self.bb_solver = BranchAndBoundSolver()

        self.create_menu()

        self.create_board()

        self.draw_board()

    # Menu bar
    def create_menu(self):

        menu_bar = tk.Menu(self.root)

        game_menu = tk.Menu(menu_bar, tearoff=0)

        game_menu.add_command(
            label="New Game",
            command=self.reset_game
        )

        game_menu.add_command(
            label="Check Solution",
            command=self.check_solution
        )

        game_menu.add_command(
            label="Solve - Backtracking",
            command=self.solve_backtracking
        )

        game_menu.add_command(
            label="Solve - Branch and Bound",
            command=self.solve_branch_bound
        )

        game_menu.add_separator()

        game_menu.add_command(
            label="Exit",
            command=self.root.destroy
        )

        menu_bar.add_cascade(
            label="Game",
            menu=game_menu
        )

        type_menu = tk.Menu(menu_bar, tearoff=0)

        type_menu.add_command(
            label="8 x 8",
            state="disabled"
        )

        menu_bar.add_cascade(
            label="Type",
            menu=type_menu
        )

        help_menu = tk.Menu(menu_bar, tearoff=0)

        help_menu.add_command(
            label="How to Play",
            command=self.show_help
        )

        help_menu.add_command(
            label="About DAA Algorithms",
            command=self.show_algorithms
        )

        menu_bar.add_cascade(
            label="Help",
            menu=help_menu
        )

        self.root.config(menu=menu_bar)

