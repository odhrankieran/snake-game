import unittest
from unittest.mock import Mock, patch

from snake import (
    GRID_HEIGHT,
    GRID_WIDTH,
    MAX_HAZARD_SNAKES,
    MAX_HAZARD_SPAWN_TICKS,
    MIN_HAZARD_SPAWN_TICKS,
    SnakeGame,
)


def make_game(
    snake,
    random_snakes_enabled=False,
    hazard_snakes=None,
    wrap_edges_enabled=False,
    max_hazard_snakes=MAX_HAZARD_SNAKES,
):
    game = SnakeGame.__new__(SnakeGame)
    game.is_playing = True
    game.game_over = False
    game.random_snakes_enabled = random_snakes_enabled
    game.wrap_edges_enabled = wrap_edges_enabled
    game.max_hazard_snakes = max_hazard_snakes
    game.snake = snake
    game.direction = (1, 0)
    game.next_direction = game.direction
    game.food = (GRID_WIDTH - 1, GRID_HEIGHT - 1)
    game.score = 0
    game.hazard_snakes = hazard_snakes or []
    game.hazard_spawn_ticks = MAX_HAZARD_SPAWN_TICKS
    game.score_label = Mock()
    game.root = Mock()
    game.draw = Mock()
    return game


class RandomHazardSnakeTests(unittest.TestCase):
    def test_hazard_snake_spawns_when_random_interval_expires(self):
        game = make_game([(10, 10), (9, 10), (8, 10)], random_snakes_enabled=True)
        game.hazard_spawn_ticks = 1

        with patch("snake.random.randint", return_value=MIN_HAZARD_SPAWN_TICKS):
            game._maybe_spawn_hazard_snake()

        self.assertEqual(len(game.hazard_snakes), 1)
        hazard_cells = set(game.hazard_snakes[0]["body"])
        self.assertTrue(hazard_cells.isdisjoint(game.snake))
        self.assertNotIn(game.food, hazard_cells)
        self.assertGreaterEqual(
            game.hazard_spawn_ticks,
            MIN_HAZARD_SPAWN_TICKS,
        )

    def test_hazard_spawning_stops_at_configured_maximum(self):
        hazards = [
            {"body": [(3, 3), (2, 3), (1, 3)], "direction": (1, 0)},
            {"body": [(6, 6), (5, 6), (4, 6)], "direction": (1, 0)},
        ]
        game = make_game(
            [(10, 10), (9, 10), (8, 10)],
            random_snakes_enabled=True,
            hazard_snakes=hazards,
            max_hazard_snakes=2,
        )
        game.hazard_spawn_ticks = 1

        game._maybe_spawn_hazard_snake()

        self.assertEqual(len(game.hazard_snakes), 2)
        self.assertEqual(game.hazard_spawn_ticks, 1)

    def test_hazard_snake_moves_independently(self):
        hazard = {"body": [(3, 3), (2, 3), (1, 3)], "direction": (1, 0)}
        game = make_game(
            [(10, 10), (9, 10), (8, 10)],
            random_snakes_enabled=True,
            hazard_snakes=[hazard],
        )

        with patch("snake.random.random", return_value=1.0):
            game._advance_hazard_snakes()

        self.assertEqual(hazard["body"], [(4, 3), (3, 3), (2, 3)])

    def test_hazard_snake_dies_when_it_moves_into_player_body(self):
        hazard = {"body": [(8, 10), (7, 10), (6, 10)], "direction": (1, 0)}
        game = make_game(
            [(10, 10), (9, 10), (8, 10)],
            random_snakes_enabled=True,
            hazard_snakes=[hazard],
        )

        with patch("snake.random.random", return_value=1.0):
            game.tick()

        self.assertEqual(game.hazard_snakes, [])
        self.assertFalse(game.game_over)

    def test_collision_with_hazard_snake_ends_game(self):
        hazard = {"body": [(12, 10), (13, 10), (14, 10)], "direction": (-1, 0)}
        game = make_game(
            [(10, 10), (9, 10), (8, 10)],
            random_snakes_enabled=True,
            hazard_snakes=[hazard],
        )

        with patch("snake.random.random", return_value=1.0):
            game.tick()

        self.assertTrue(game.game_over)
        game.root.after.assert_not_called()

    def test_any_hazard_segment_touching_player_head_counts_as_collision(self):
        hazard = {"body": [(10, 9), (10, 10), (10, 11)], "direction": (0, -1)}
        game = make_game(
            [(10, 10), (9, 10), (8, 10)],
            random_snakes_enabled=True,
            hazard_snakes=[hazard],
        )

        self.assertTrue(game._collides_with_hazard_snake())

    def test_hazard_touching_player_body_away_from_head_is_not_a_collision(self):
        hazard = {"body": [(9, 9), (9, 10), (9, 11)], "direction": (0, -1)}
        game = make_game(
            [(10, 10), (9, 10), (8, 10)],
            random_snakes_enabled=True,
            hazard_snakes=[hazard],
        )

        self.assertFalse(game._collides_with_hazard_snake())

    def test_hazard_snakes_are_ignored_when_option_is_disabled(self):
        game = make_game([(10, 10), (9, 10), (8, 10)])
        game._advance_hazard_snakes = Mock()
        game._maybe_spawn_hazard_snake = Mock()

        game.tick()

        game._advance_hazard_snakes.assert_not_called()
        game._maybe_spawn_hazard_snake.assert_not_called()


class SnakeDrawingTests(unittest.TestCase):
    def test_player_and_hazard_snakes_draw_directional_eyes(self):
        hazard = {"body": [(3, 3), (2, 3), (1, 3)], "direction": (0, 1)}
        game = make_game(
            [(10, 10), (9, 10), (8, 10)],
            hazard_snakes=[hazard],
        )
        del game.draw
        game.canvas = Mock()

        game.draw()

        self.assertEqual(game.canvas.create_oval.call_count, 8)
        eye_calls = game.canvas.create_oval.call_args_list
        white_eyes = [call.args for call in eye_calls if call.kwargs["fill"] == "#f9fafb"]
        dark_pupils = [call for call in eye_calls if call.kwargs["fill"] == "#111827"]
        self.assertEqual(len(white_eyes), 4)
        self.assertEqual(len(dark_pupils), 4)
        self.assertEqual(
            white_eyes,
            [
                (212.5, 203.5, 217.5, 208.5),
                (212.5, 211.5, 217.5, 216.5),
                (71.5, 72.5, 76.5, 77.5),
                (63.5, 72.5, 68.5, 77.5),
            ],
        )


class WallWraparoundTests(unittest.TestCase):
    def test_player_wraps_across_each_edge_when_enabled(self):
        cases = (
            ((GRID_WIDTH - 1, 5), (1, 0), (0, 5)),
            ((0, 5), (-1, 0), (GRID_WIDTH - 1, 5)),
            ((5, GRID_HEIGHT - 1), (0, 1), (5, 0)),
            ((5, 0), (0, -1), (5, GRID_HEIGHT - 1)),
        )

        for head, direction, expected_head in cases:
            with self.subTest(head=head, direction=direction):
                game = make_game(
                    [head, (head[0] - direction[0], head[1] - direction[1])],
                    wrap_edges_enabled=True,
                )
                game.direction = direction
                game.next_direction = direction

                game.tick()

                self.assertEqual(game.snake[0], expected_head)
                self.assertFalse(game.game_over)

    def test_player_still_hits_wall_when_wraparound_is_disabled(self):
        game = make_game([(GRID_WIDTH - 1, 5), (GRID_WIDTH - 2, 5)])

        game.tick()

        self.assertTrue(game.game_over)
        self.assertEqual(game.snake[0], (GRID_WIDTH - 1, 5))

    def test_hazard_snake_wraps_when_option_is_enabled(self):
        hazard = {
            "body": [
                (GRID_WIDTH - 1, 3),
                (GRID_WIDTH - 2, 3),
                (GRID_WIDTH - 3, 3),
            ],
            "direction": (1, 0),
        }
        game = make_game(
            [(10, 10), (9, 10), (8, 10)],
            random_snakes_enabled=True,
            hazard_snakes=[hazard],
            wrap_edges_enabled=True,
        )

        with patch("snake.random.random", return_value=1.0):
            game._advance_hazard_snakes()

        self.assertEqual(hazard["body"][0], (0, 3))


if __name__ == "__main__":
    unittest.main()
