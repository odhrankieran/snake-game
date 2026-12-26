import random
import tkinter as tk


CELL_SIZE = 20
GRID_WIDTH = 30
GRID_HEIGHT = 20
SPEED_MS = 120
HAZARD_SNAKE_LENGTH = 3
MAX_HAZARD_SNAKES = 10
MIN_HAZARD_SPAWN_TICKS = 40
MAX_HAZARD_SPAWN_TICKS = 100
DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))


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
        self.random_snakes_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            self.menu_frame,
            text="Random roaming snakes",
            variable=self.random_snakes_var,
        ).pack(pady=5)
        hazard_limit_frame = tk.Frame(self.menu_frame)
        hazard_limit_frame.pack(pady=5)
        tk.Label(hazard_limit_frame, text="Maximum hazard snakes:").pack(
            side=tk.LEFT,
            padx=(0, 8),
        )
        self.max_hazard_snakes_var = tk.IntVar(value=MAX_HAZARD_SNAKES)
        tk.Spinbox(
            hazard_limit_frame,
            from_=1,
            to=MAX_HAZARD_SNAKES,
            width=3,
            textvariable=self.max_hazard_snakes_var,
            state="readonly",
        ).pack(side=tk.LEFT)
        tk.Label(
            self.menu_frame,
            text="When enabled, blue snakes end the game if they touch your head.",
            font=("Arial", 10),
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
        self.wrap_edges_enabled = False
        self.random_snakes_enabled = False

    def start_game(self):
        self.wrap_edges_enabled = self.wrap_edges_var.get()
        self.random_snakes_enabled = self.random_snakes_var.get()
        self.max_hazard_snakes = self.max_hazard_snakes_var.get()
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
        self.hazard_snakes = []
        self.hazard_spawn_ticks = (
            random.randint(MIN_HAZARD_SPAWN_TICKS, MAX_HAZARD_SPAWN_TICKS)
            if self.random_snakes_enabled
            else None
        )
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
        occupied_cells = set(self.snake)
        for hazard_snake in self.hazard_snakes:
            occupied_cells.update(hazard_snake["body"])
        empty_cells = [
            (x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if (x, y) not in occupied_cells
        ]
        self.food = random.choice(empty_cells) if empty_cells else None

    def _spawn_hazard_snake(self):
        occupied_cells = set(self.snake)
        if self.food is not None:
            occupied_cells.add(self.food)
        for hazard_snake in self.hazard_snakes:
            occupied_cells.update(hazard_snake["body"])

        possible_spawns = []
        for x in range(GRID_WIDTH):
            for y in range(GRID_HEIGHT):
                for direction in DIRECTIONS:
                    dx, dy = direction
                    body = [
                        (x - dx * offset, y - dy * offset)
                        for offset in range(HAZARD_SNAKE_LENGTH)
                    ]
                    if all(
                        0 <= cell_x < GRID_WIDTH and 0 <= cell_y < GRID_HEIGHT
                        for cell_x, cell_y in body
                    ) and not occupied_cells.intersection(body):
                        possible_spawns.append((body, direction))

        if not possible_spawns:
            return False

        body, direction = random.choice(possible_spawns)
        self.hazard_snakes.append({"body": body, "direction": direction})
        return True

    def _maybe_spawn_hazard_snake(self):
        if (
            not self.random_snakes_enabled
            or len(self.hazard_snakes) >= self.max_hazard_snakes
        ):
            return

        self.hazard_spawn_ticks -= 1
        if self.hazard_spawn_ticks <= 0:
            self._spawn_hazard_snake()
            self.hazard_spawn_ticks = random.randint(
                MIN_HAZARD_SPAWN_TICKS,
                MAX_HAZARD_SPAWN_TICKS,
            )

    def _advance_hazard_snakes(self):
        for hazard_snake in self.hazard_snakes[:]:
            body = hazard_snake["body"]
            other_hazard_cells = {
                cell
                for other_snake in self.hazard_snakes
                if other_snake is not hazard_snake
                for cell in other_snake["body"]
            }
            reverse_direction = tuple(-value for value in hazard_snake["direction"])
            possible_directions = []
            for direction in DIRECTIONS:
                if direction == reverse_direction:
                    continue

                dx, dy = direction
                new_head = (body[0][0] + dx, body[0][1] + dy)
                if self.wrap_edges_enabled:
                    new_head = (new_head[0] % GRID_WIDTH, new_head[1] % GRID_HEIGHT)
                if (
                    (
                        self.wrap_edges_enabled
                        or (
                            0 <= new_head[0] < GRID_WIDTH
                            and 0 <= new_head[1] < GRID_HEIGHT
                        )
                    )
                    and new_head not in body[:-1]
                    and new_head not in other_hazard_cells
                    and new_head != self.food
                ):
                    possible_directions.append(direction)

            if not possible_directions:
                continue

            direction = hazard_snake["direction"]
            if direction not in possible_directions or random.random() < 0.15:
                direction = random.choice(possible_directions)

            dx, dy = direction
            new_head = (body[0][0] + dx, body[0][1] + dy)
            if self.wrap_edges_enabled:
                new_head = (new_head[0] % GRID_WIDTH, new_head[1] % GRID_HEIGHT)
            if new_head in self.snake[1:]:
                self.hazard_snakes.remove(hazard_snake)
                continue
            body.insert(0, new_head)
            body.pop()
            hazard_snake["direction"] = direction

    def _collides_with_hazard_snake(self):
        player_head = self.snake[0]
        return any(
            player_head in hazard_snake["body"]
            for hazard_snake in self.hazard_snakes
        )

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

    def draw_eyes(self, position, direction):
        x, y = position
        dx, dy = direction
        center_x = x * CELL_SIZE + CELL_SIZE / 2
        center_y = y * CELL_SIZE + CELL_SIZE / 2
        perpendicular = (-dy, dx)

        for side in (-1, 1):
            eye_x = center_x + dx * 5 + perpendicular[0] * side * 4
            eye_y = center_y + dy * 5 + perpendicular[1] * side * 4
            eye_radius = 2.5
            self.canvas.create_oval(
                eye_x - eye_radius,
                eye_y - eye_radius,
                eye_x + eye_radius,
                eye_y + eye_radius,
                fill="#f9fafb",
                outline="#f9fafb",
            )
            pupil_x = eye_x + dx
            pupil_y = eye_y + dy
            pupil_radius = 1
            self.canvas.create_oval(
                pupil_x - pupil_radius,
                pupil_y - pupil_radius,
                pupil_x + pupil_radius,
                pupil_y + pupil_radius,
                fill="#111827",
                outline="#111827",
            )

    def draw(self):
        self.canvas.delete("all")
        for segment in self.snake:
            self.draw_cell(segment, "#34d399")
        for hazard_snake in self.hazard_snakes:
            for segment in hazard_snake["body"]:
                self.draw_cell(segment, "#60a5fa")
        self.draw_eyes(self.snake[0], self.direction)
        for hazard_snake in self.hazard_snakes:
            self.draw_eyes(hazard_snake["body"][0], hazard_snake["direction"])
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
        if self.wrap_edges_enabled:
            new_head = (new_head[0] % GRID_WIDTH, new_head[1] % GRID_HEIGHT)
        growing = new_head == self.food
        body_to_check = self.snake if growing else self.snake[:-1]

        if (
            (
                not self.wrap_edges_enabled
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

        if self.random_snakes_enabled:
            if self._collides_with_hazard_snake():
                self.game_over = True
            else:
                self._advance_hazard_snakes()
                if self._collides_with_hazard_snake():
                    self.game_over = True
                else:
                    self._maybe_spawn_hazard_snake()

        self.draw()
        if not self.game_over:
            self.root.after(SPEED_MS, self.tick)


if __name__ == "__main__":
    window = tk.Tk()
    SnakeGame(window)
    window.mainloop()
