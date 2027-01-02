import tkinter as tk
from tkinter import messagebox

from config import (
    GRID_SIZE,
    CELL_SIZE,
    BOARD_X,
    BOARD_Y,
    WINDOW_WIDTH,
    WINDOW_HEIGHT
)

from game_engine import GameEngine

from algorithms import (
    BacktrackingSolver,
    BranchAndBoundSolver
)


# ---------------- COLOUR THEME ----------------

BACKGROUND = "#E8EDF2"       
GRID_COLOR = "#AAB7C4"       
TREE_CELL = "#D9E8D5"        
TREE_COLOR = "#176B4D"     
TENT_COLOR = "#E5A04B"       
GRASS_COLOR = "#DCE7F2"      
NORMAL_CELL = "#FFFFFF"   
BUTTON_COLOR = "#34495E"    
BUTTON_ACTIVE = "#223548"    
BUTTON_TEXT = "#FFFFFF"

TEXT_COLOR = "#263746"

class TentsGame:

    def __init__(self, root):

        self.root = root

        self.root.title("Tents - Forest Puzzle")

        self.root.geometry(
            f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}"
        )

        self.root.minsize(500, 450)

        self.root.resizable(True, True)

        self.root.configure(bg=BACKGROUND)

        self.fullscreen = False

        self.engine = GameEngine()

        self.bt_solver = BacktrackingSolver()

        self.bb_solver = BranchAndBoundSolver()

        self.cell_size = CELL_SIZE

        self.board_x = BOARD_X

        self.board_y = BOARD_Y

        self.create_menu()

        self.create_board()

        self.root.bind(
            "<F11>",
            self.toggle_fullscreen
        )

        self.root.bind(
            "<Escape>",
            self.exit_fullscreen
        )

        self.draw_board()

    # ---------------- FULL SCREEN ----------------

    def toggle_fullscreen(self, event=None):

        self.fullscreen = not self.fullscreen

        self.root.attributes(
            "-fullscreen",
            self.fullscreen
        )

    def exit_fullscreen(self, event=None):

        self.fullscreen = False

        self.root.attributes(
            "-fullscreen",
            False
        )

    # ---------------- MENU ----------------

    def create_menu(self):

        menu_bar = tk.Menu(
            self.root,
            bg="#E1EDE5",
            fg=TEXT_COLOR,
            activebackground="#B9DCC7",
            activeforeground=TEXT_COLOR
        )

        game_menu = tk.Menu(
            menu_bar,
            tearoff=0,
            bg="#F1F5F2",
            fg=TEXT_COLOR
        )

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
            label="Full Screen (F11)",
            command=self.toggle_fullscreen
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

        type_menu = tk.Menu(
            menu_bar,
            tearoff=0,
            bg="#F1F5F2",
            fg=TEXT_COLOR
        )

        type_menu.add_command(
            label="8 x 8",
            state="disabled"
        )

        menu_bar.add_cascade(
            label="Type",
            menu=type_menu
        )

        help_menu = tk.Menu(
            menu_bar,
            tearoff=0,
            bg="#F1F5F2",
            fg=TEXT_COLOR
        )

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

    # ---------------- CREATE BOARD ----------------

    def create_board(self):

        self.canvas = tk.Canvas(
            self.root,
            bg=BACKGROUND,
            highlightthickness=0
        )

        self.canvas.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=5
        )

        self.canvas.bind(
            "<Button-1>",
            self.left_click
        )

        self.canvas.bind(
            "<Button-3>",
            self.right_click
        )

        self.canvas.bind(
            "<Configure>",
            self.on_resize
        )

        self.status = tk.Label(
            self.root,
            text="Place tents next to the trees.",
            font=("Arial", 11, "bold"),
            fg=TEXT_COLOR,
            bg=BACKGROUND
        )

        self.status.pack(pady=5)

        buttons = tk.Frame(
            self.root,
            bg=BACKGROUND
        )

        buttons.pack(pady=8)

        self.create_button(
            buttons,
            "Backtracking",
            self.solve_backtracking
        )

        self.create_button(
            buttons,
            "Branch & Bound",
            self.solve_branch_bound
        )

        self.create_button(
            buttons,
            "Check",
            self.check_solution
        )

        self.create_button(
            buttons,
            "Reset",
            self.reset_game
        )

    # ---------------- BUTTON STYLE ----------------

    def create_button(self, parent, text, command):

        button = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Arial", 10, "bold"),
            bg=BUTTON_COLOR,
            fg=BUTTON_TEXT,
            activebackground=BUTTON_ACTIVE,
            activeforeground=BUTTON_TEXT,
            relief="flat",
            padx=15,
            pady=7,
            cursor="hand2",
            borderwidth=0
        )

        button.pack(
            side="left",
            padx=6
        )

        return button

    # ---------------- RESIZE BOARD ----------------

    def on_resize(self, event):

        width = event.width

        height = event.height

        available_width = width - 70

        available_height = height - 55

        new_size = min(
            available_width // GRID_SIZE,
            available_height // GRID_SIZE
        )

        self.cell_size = max(20, new_size)

        board_width = (
            GRID_SIZE * self.cell_size + 45
        )

        board_height = (
            GRID_SIZE * self.cell_size + 45
        )

        self.board_x = (width - board_width) // 2

        self.board_y = (height - board_height) // 2

        self.draw_board()

    # ---------------- GET CELL ----------------

    def get_cell(self, event):

        c = (
            event.x - self.board_x
        ) // self.cell_size

        r = (
            event.y - self.board_y
        ) // self.cell_size

        if (
            0 <= r < GRID_SIZE
            and 0 <= c < GRID_SIZE
        ):

            return r, c

        return None

    # ---------------- DRAW TREE ----------------

    def draw_tree(self, x, y):

        size = self.cell_size

        cx = x + size // 2

        cy = y + size // 2

        scale = size / 40

        self.canvas.create_rectangle(
            cx - 2 * scale,
            cy + 4 * scale,
            cx + 2 * scale,
            cy + 15 * scale,
            fill="#8B5A2B",
            outline=""
        )

        self.canvas.create_oval(
            cx - 13 * scale,
            cy - 10 * scale,
            cx + 2 * scale,
            cy + 5 * scale,
            fill=TREE_COLOR,
            outline=TREE_COLOR
        )

        self.canvas.create_oval(
            cx - 4 * scale,
            cy - 14 * scale,
            cx + 12 * scale,
            cy + 4 * scale,
            fill=TREE_COLOR,
            outline=TREE_COLOR
        )

        self.canvas.create_oval(
            cx - 9 * scale,
            cy - 16 * scale,
            cx + 8 * scale,
            cy,
            fill=TREE_COLOR,
            outline=TREE_COLOR
        )

    # ---------------- DRAW TENT ----------------

    def draw_tent(self, x, y):

        size = self.cell_size

        cx = x + size // 2

        cy = y + size // 2

        scale = size / 40

        self.canvas.create_polygon(
            cx,
            cy - 12 * scale,
            cx - 12 * scale,
            cy + 11 * scale,
            cx + 12 * scale,
            cy + 11 * scale,
            fill=TENT_COLOR,
            outline="#A65320",
            width=max(1, int(2 * scale))
        )

    # ---------------- DRAW BOARD ----------------

    def draw_board(self):

        if not hasattr(self, "canvas"):
            return

        self.canvas.delete("all")

        size = self.cell_size

        bx = self.board_x

        by = self.board_y

        for r in range(GRID_SIZE):

            for c in range(GRID_SIZE):

                x = bx + c * size

                y = by + r * size

                position = (r, c)

                color = NORMAL_CELL

                if position in self.engine.trees:

                    color = TREE_CELL

                elif position in self.engine.grass:

                    color = GRASS_COLOR

                self.canvas.create_rectangle(
                    x,
                    y,
                    x + size,
                    y + size,
                    fill=color,
                    outline=GRID_COLOR,
                    width=max(1, size // 40)
                )

                if position in self.engine.trees:

                    self.draw_tree(x, y)

                elif position in self.engine.tents:

                    self.draw_tent(x, y)

        # Row numbers
        for r in range(GRID_SIZE):

            x = bx + GRID_SIZE * size + 22

            y = by + r * size + size // 2

            self.canvas.create_text(
                x,
                y,
                text=str(self.engine.row_targets[r]),
                font=(
                    "Arial",
                    max(10, int(size * 0.35)),
                    "bold"
                ),
                fill=TEXT_COLOR
            )

        # Column numbers
        for c in range(GRID_SIZE):

            x = bx + c * size + size // 2

            y = by + GRID_SIZE * size + 22

            self.canvas.create_text(
                x,
                y,
                text=str(self.engine.col_targets[c]),
                font=(
                    "Arial",
                    max(10, int(size * 0.35)),
                    "bold"
                ),
                fill=TEXT_COLOR
            )

    # ---------------- LEFT CLICK ----------------

    def left_click(self, event):

        position = self.get_cell(event)

        if position is None:
            return

        r, c = position

        if self.engine.toggle_tent(r, c):

            self.draw_board()

            self.status.config(
                text="Tent placement updated."
            )

        else:

            self.status.config(
                text="Invalid position for a tent."
            )

    # ---------------- RIGHT CLICK ----------------

    def right_click(self, event):

        position = self.get_cell(event)

        if position is None:
            return

        r, c = position

        if self.engine.mark_grass(r, c):

            self.draw_board()

            self.status.config(
                text="Grass cell updated."
            )

    # ---------------- CHECK SOLUTION ----------------

    def check_solution(self):

        if self.engine.check_win():

            messagebox.showinfo(
                "Tents",
                "Congratulations! Puzzle solved!"
            )

            self.status.config(
                text="Puzzle completed successfully!"
            )

        else:

            messagebox.showwarning(
                "Tents",
                "The current arrangement is not correct."
            )

    # ---------------- BACKTRACKING ----------------

    def solve_backtracking(self):

        solution = self.bt_solver.solve(
            self.engine
        )

        if solution is None:

            messagebox.showerror(
                "Backtracking",
                "No solution found."
            )

            return

        self.engine.tents = set(solution)

        self.engine.grass.clear()

        self.draw_board()

        self.status.config(
            text=(
                f"Backtracking | "
                f"Nodes: {self.bt_solver.nodes} | "
                f"Backtracks: {self.bt_solver.backtracks} | "
                f"Time: {self.bt_solver.execution_time:.3f} ms"
            )
        )

    # ---------------- BRANCH AND BOUND ----------------

    def solve_branch_bound(self):

        solution = self.bb_solver.solve(
            self.engine
        )

        if solution is None:

            messagebox.showerror(
                "Branch and Bound",
                "No solution found."
            )

            return

        self.engine.tents = set(solution)

        self.engine.grass.clear()

        self.draw_board()

        self.status.config(
            text=(
                f"Branch & Bound | "
                f"Nodes: {self.bb_solver.nodes} | "
                f"Pruned: {self.bb_solver.pruned} | "
                f"Time: {self.bb_solver.execution_time:.3f} ms"
            )
        )

    # ---------------- RESET ----------------

    def reset_game(self):

        self.engine.reset_game()

        self.draw_board()

        self.status.config(
            text="New random puzzle generated!"
        )

    # ---------------- HELP ----------------

    def show_help(self):

        messagebox.showinfo(
            "How to Play",

            "1. Every tree must be matched with one tent.\n"
            "2. Tents must be horizontally or vertically "
            "adjacent to their matched tree.\n"
            "3. Tents cannot touch, even diagonally.\n"
            "4. Follow the row and column numbers.\n"
            "5. Left click to place/remove tents.\n"
            "6. Right click to mark grass."
        )

    # ---------------- ALGORITHM INFORMATION ----------------

    def show_algorithms(self):

        messagebox.showinfo(
            "DAA Algorithms",

            "BACKTRACKING\n"
            "Uses recursion to place tents one by one. "
            "If a placement violates a constraint, "
            "it backtracks.\n\n"

            "BRANCH AND BOUND\n"
            "Uses bounds on remaining row and column "
            "requirements to prune impossible branches."
        )


if __name__ == "__main__":

    root = tk.Tk()

    game = TentsGame(root)

    root.mainloop()
