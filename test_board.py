"""Tests unitaires de la classe Board (sans fenetre Pygame).

Lancer avec :  python -m unittest -v test_board
"""
import unittest
from main import Board


def count_tiles(grid):
    """Retourne le nombre de cases non vides dans la grille."""
    total = 0
    for row in grid:
        for value in row:
            if value != 0:
                total += 1
    return total


class TestStart(unittest.TestCase):
    """Tests du plateau de depart."""

    def test_grid_is_4x4(self):
        board = Board()
        self.assertEqual(len(board.grid), 4)
        self.assertEqual(len(board.grid[0]), 4)

    def test_two_tiles_at_start(self):
        board = Board()
        self.assertEqual(count_tiles(board.grid), 2)

    def test_start_tiles_are_2_or_4(self):
        board = Board()
        for row in board.grid:
            for value in row:
                self.assertIn(value, [0, 2, 4])

    def test_add_tile_adds_exactly_one(self):
        board = Board()
        board.add_tile()
        self.assertEqual(count_tiles(board.grid), 3)

    def test_add_tile_on_full_board_does_nothing(self):
        board = Board()
        board.grid = [[2, 4, 2, 4], [4, 2, 4, 2], [2, 4, 2, 4], [4, 2, 4, 2]]
        board.add_tile()
        self.assertEqual(count_tiles(board.grid), 16)


class TestRowMoves(unittest.TestCase):
    """Tests des deplacements d'une seule ligne."""

    def setUp(self):
        self.board = Board()

    def test_compress_row(self):
        self.assertEqual(self.board.compress_row([0, 2, 0, 4]), [2, 4, 0, 0])

    def test_merge_two_equal(self):
        self.assertEqual(self.board.move_row_left([2, 2, 4, 0]), [4, 4, 0, 0])

    def test_merge_with_gap(self):
        self.assertEqual(self.board.move_row_left([2, 0, 2, 4]), [4, 4, 0, 0])

    def test_each_tile_merges_only_once(self):
        self.assertEqual(self.board.move_row_left([2, 2, 2, 2]), [4, 4, 0, 0])

    def test_three_equal_tiles(self):
        self.assertEqual(self.board.move_row_left([4, 4, 4, 0]), [8, 4, 0, 0])

    def test_no_merge_if_different(self):
        self.assertEqual(self.board.move_row_left([2, 4, 8, 16]), [2, 4, 8, 16])

    def test_move_row_right(self):
        self.assertEqual(self.board.move_row_right([2, 0, 2, 4]), [0, 0, 4, 4])

    def test_move_row_right_three_equal(self):
        self.assertEqual(self.board.move_row_right([4, 4, 4, 0]), [0, 0, 4, 8])


class TestBoardMoves(unittest.TestCase):
    """Tests des deplacements sur tout le plateau."""

    def setUp(self):
        self.board = Board()
        self.board.grid = [
            [2, 0, 0, 4],
            [0, 0, 0, 0],
            [2, 0, 2, 0],
            [4, 0, 0, 4],
        ]

    def test_columns_up(self):
        self.board.move_columns(True)
        self.assertEqual(self.board.grid, [
            [4, 0, 2, 8],
            [4, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
        ])

    def test_columns_down(self):
        self.board.move_columns(False)
        self.assertEqual(self.board.grid, [
            [0, 0, 0, 0],
            [0, 0, 0, 0],
            [4, 0, 0, 0],
            [4, 0, 2, 8],
        ])

    def test_rows_left(self):
        self.board.move_rows(True)
        self.assertEqual(self.board.grid, [
            [2, 4, 0, 0],
            [0, 0, 0, 0],
            [4, 0, 0, 0],
            [8, 0, 0, 0],
        ])

    def test_rows_right(self):
        self.board.move_rows(False)
        self.assertEqual(self.board.grid, [
            [0, 0, 2, 4],
            [0, 0, 0, 0],
            [0, 0, 0, 4],
            [0, 0, 0, 8],
        ])

    def test_get_and_set_column(self):
        self.assertEqual(self.board.get_column(0), [2, 0, 2, 4])
        self.board.set_column(1, [8, 8, 8, 8])
        self.assertEqual(self.board.get_column(1), [8, 8, 8, 8])


class TestNewTileRule(unittest.TestCase):
    """Une nouvelle tuile apparait seulement si le plateau a change."""

    def test_no_new_tile_if_nothing_moves(self):
        board = Board()
        board.grid = [[2, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
        moved = board.move("left")
        self.assertFalse(moved)
        self.assertEqual(count_tiles(board.grid), 1)

    def test_new_tile_if_board_changes(self):
        board = Board()
        board.grid = [[0, 2, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
        moved = board.move("left")
        self.assertTrue(moved)
        self.assertEqual(count_tiles(board.grid), 2)

    def test_unknown_direction_does_nothing(self):
        board = Board()
        board.grid = [[0, 2, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
        moved = board.move("diagonal")
        self.assertFalse(moved)


class TestEndOfGame(unittest.TestCase):
    """Tests de la victoire et de la defaite."""

    def setUp(self):
        self.board = Board()

    def test_win_when_2048_present(self):
        self.board.grid = [[2048, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
        self.assertTrue(self.board.has_won())

    def test_no_win_without_2048(self):
        self.board.grid = [[1024, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
        self.assertFalse(self.board.has_won())

    def test_two_1024_merge_into_win(self):
        self.board.grid = [[1024, 1024, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
        self.board.move("left")
        self.assertTrue(self.board.has_won())

    def test_lost_when_full_and_no_merge(self):
        self.board.grid = [[2, 4, 2, 4], [4, 2, 4, 2], [2, 4, 2, 4], [4, 2, 4, 2]]
        self.assertTrue(self.board.has_lost())

    def test_not_lost_with_empty_cell(self):
        self.board.grid = [[2, 4, 2, 4], [4, 2, 4, 2], [2, 4, 2, 4], [4, 2, 4, 0]]
        self.assertFalse(self.board.has_lost())

    def test_not_lost_if_horizontal_merge_possible(self):
        self.board.grid = [[2, 2, 4, 8], [4, 8, 16, 32], [8, 16, 32, 64], [16, 32, 64, 128]]
        self.assertFalse(self.board.has_lost())

    def test_not_lost_if_vertical_merge_possible(self):
        self.board.grid = [[2, 4, 8, 16], [2, 8, 16, 32], [8, 16, 32, 64], [16, 32, 64, 128]]
        self.assertFalse(self.board.has_lost())

    def test_not_lost_if_merge_only_in_last_row(self):
        # Test ajoute apres un bug : seule la 1ere ligne etait verifiee
        self.board.grid = [[2, 4, 8, 16], [4, 8, 16, 32], [8, 16, 32, 64], [16, 32, 64, 64]]
        self.assertFalse(self.board.has_lost())


if __name__ == "__main__":
    unittest.main()
