import unittest
from unittest.mock import Mock

from snake import GRID_HEIGHT, GRID_WIDTH, SnakeGame


def make_game(head, direction, wrap_edges):
    game = SnakeGame.__new__(SnakeGame)
    game.is_playing = True
    game.game_over = False
    game.wrap_edges = wrap_edges
    game.snake = [head, (head[0] - direction[0], head[1] - direction[1])]
    game.direction = direction
    game.next_direction = direction
    game.food = None
    game.score = 0
    game.score_label = Mock()
    game.root = Mock()
    game.draw = Mock()
    return game


class SnakeWraparoundTests(unittest.TestCase):
    def test_snake_wraps_across_each_edge_when_enabled(self):
        cases = (
            ((GRID_WIDTH - 1, 5), (1, 0), (0, 5)),
            ((0, 5), (-1, 0), (GRID_WIDTH - 1, 5)),
            ((5, GRID_HEIGHT - 1), (0, 1), (5, 0)),
            ((5, 0), (0, -1), (5, GRID_HEIGHT - 1)),
        )

        for head, direction, expected_head in cases:
            with self.subTest(head=head, direction=direction):
                game = make_game(head, direction, wrap_edges=True)
                game.tick()
                self.assertEqual(game.snake[0], expected_head)
                self.assertFalse(game.game_over)

    def test_hitting_edge_ends_game_when_wraparound_is_disabled(self):
        game = make_game((GRID_WIDTH - 1, 5), (1, 0), wrap_edges=False)

        game.tick()

        self.assertTrue(game.game_over)
        self.assertEqual(game.snake[0], (GRID_WIDTH - 1, 5))


if __name__ == "__main__":
    unittest.main()
