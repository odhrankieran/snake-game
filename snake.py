import random
import tkinter as tk


CELL_SIZE = 20
GRID_WIDTH = 30
GRID_HEIGHT = 20
SPEED_MS = 120


class SnakeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Snake")

        self.menu_frame = tk.Frame(root, padx=24, pady=24)
        self.menu_frame.pack()
        tk.Label(
            self.menu_frame,
            text="Snake",
            font=("Arial", 24, "bold"),
        ).pack(pady=(0, 12))
        self.wrap_edges_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            self.menu_frame,
            text="Wrap through screen edges",
            variable=self.wrap_edges_var,
        ).pack(pady=5)
        tk.Button(self.menu_frame, text="Start game", command=self.start_game).pack(pady=10)

        self.game_frame = tk.Frame(root)
        self.canvas = tk.Canvas(
            self.game_frame,
            width=GRID_WIDTH * CELL_SIZE,
            height=GRID_HEIGHT * CELL_SIZE,
            bg="#111827",
            highlightthickness=0,
        )
        self.canvas.pack()
        self.score_label = tk.Label(self.game_frame, text="Score: 0", font=("Arial", 14))
        self.score_label.pack(pady=5)

        self.root.bind("<Up>", lambda event: self.change_direction(0, -1))
        self.root.bind("<Down>", lambda event: self.change_direction(0, 1))
        self.root.bind("<Left>", lambda event: self.change_direction(-1, 0))
        self.root.bind("<Right>", lambda event: self.change_direction(1, 0))
        self.root.bind("<Return>", self.handle_enter)

        self.is_playing = False
        self.game_over = False

    def start_game(self):
        self.wrap_edges = self.wrap_edges_var.get()
        self.menu_frame.pack_forget()
        self.game_frame.pack()
        self.is_playing = True
        self.restart()

    def handle_enter(self, event=None):
        if not self.is_playing:
            self.start_game()
        elif self.game_over:
            self.restart()

    def restart(self, event=None):
        self.snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2),
                      (GRID_WIDTH // 2 - 1, GRID_HEIGHT // 2),
                      (GRID_WIDTH // 2 - 2, GRID_HEIGHT // 2)]
        self.direction = (1, 0)
        self.next_direction = self.direction
        self.score = 0
        self.game_over = False
        self.score_label.config(text="Score: 0")
        self.place_food()
        self.draw()
        self.tick()

    def change_direction(self, dx, dy):
        if self.is_playing and not self.game_over and (
            (dx, dy) != (-self.direction[0], -self.direction[1])
        ):
            self.next_direction = (dx, dy)

    def place_food(self):
        empty_cells = [
            (x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if (x, y) not in self.snake
        ]
        self.food = random.choice(empty_cells) if empty_cells else None

    def draw_cell(self, position, color):
        x, y = position
        self.canvas.create_rectangle(
            x * CELL_SIZE,
            y * CELL_SIZE,
            (x + 1) * CELL_SIZE,
            (y + 1) * CELL_SIZE,
            fill=color,
            outline="#111827",
        )

    def draw(self):
        self.canvas.delete("all")
        for segment in self.snake:
            self.draw_cell(segment, "#34d399")
        if self.food is not None:
            self.draw_cell(self.food, "#fb7185")
        if self.game_over:
            self.canvas.create_text(
                GRID_WIDTH * CELL_SIZE // 2,
                GRID_HEIGHT * CELL_SIZE // 2,
                text="Game over! Press Enter to restart",
                fill="white",
                font=("Arial", 16, "bold"),
            )

    def tick(self):
        if self.game_over:
            return

        self.direction = self.next_direction
        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)
        if self.wrap_edges:
            new_head = (new_head[0] % GRID_WIDTH, new_head[1] % GRID_HEIGHT)
        growing = new_head == self.food
        body_to_check = self.snake if growing else self.snake[:-1]

        if (
            (
                not self.wrap_edges
                and (
                    new_head[0] < 0
                    or new_head[0] >= GRID_WIDTH
                    or new_head[1] < 0
                    or new_head[1] >= GRID_HEIGHT
                )
            )
            or new_head in body_to_check
        ):
            self.game_over = True
            self.draw()
            return

        self.snake.insert(0, new_head)
        if growing:
            self.score += 1
            self.score_label.config(text=f"Score: {self.score}")
            self.place_food()
            if self.food is None:
                self.game_over = True
        else:
            self.snake.pop()

        self.draw()
        if not self.game_over:
            self.root.after(SPEED_MS, self.tick)


if __name__ == "__main__":
    window = tk.Tk()
    SnakeGame(window)
    window.mainloop()
