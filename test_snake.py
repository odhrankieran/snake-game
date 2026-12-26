import unittest
from unittest.mock import Mock, patch

from snake import (
    GRID_HEIGHT,
    GRID_WIDTH,
    MAX_HAZARD_SPAWN_TICKS,
    MIN_HAZARD_SPAWN_TICKS,
    SnakeGame,
)


def make_game(snake, random_snakes_enabled=False, hazard_snakes=None):
    game = SnakeGame.__new__(SnakeGame)
    game.is_playing = True
    game.game_over = False
    game.random_snakes_enabled = random_snakes_enabled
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

    def test_hazard_snakes_are_ignored_when_option_is_disabled(self):
        game = make_game([(10, 10), (9, 10), (8, 10)])
        game._advance_hazard_snakes = Mock()
        game._maybe_spawn_hazard_snake = Mock()

        game.tick()

        game._advance_hazard_snakes.assert_not_called()
        game._maybe_spawn_hazard_snake.assert_not_called()


if __name__ == "__main__":
    unittest.main()
