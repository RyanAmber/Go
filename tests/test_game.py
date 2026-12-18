import unittest
import numpy as np
from unittest.mock import patch
from src.game import Game, GameUI
from src.utils import Stone
from tests.utils import (
    capture1, capture2, capture3,
    self_destruct1, self_destruct2, self_destruct3)

class TestCoordinateParsing(unittest.TestCase):
    def setUp(self):
        self.ui = GameUI({
            'black_stone': 'b',
            'white_stone': 'w',
            'board_size': 19,
            'enable_self_destruct': True,
        })

    def test_numeric_coordinates_match_letter_coordinates(self):
        self.assertEqual(self.ui._parse_coordinates('10 10'), (10, 10))
        self.assertEqual(self.ui._parse_coordinates('10 10'),
                         self.ui._parse_coordinates('A A'))

class TestBoard(unittest.TestCase):
    '''
    Test case for placement of stones on the board
    '''
    def setUp(self):
        self.black_stone = 'b'
        self.white_Stone = 'w'
        self.board_size = 7

        configs = {'black_stone': self.black_stone,
                   'white_stone': self.white_Stone,
                   'board_size': self.board_size,
                   'enable_self_destruct': True
        }

        self.game = Game(configs)

    def test__place_stone(self):
        self.game.place_black(4, 4)
        self.game.place_white(4, 5)
        self.assertEqual(self.game.board[4, 4], Stone.BLACK)
        self.assertEqual(self.game.board[4, 5], Stone.WHITE)
        self.assertEqual(np.where(self.game.board == Stone.BLACK), (4, 4))
        self.assertEqual(np.where(self.game.board == Stone.WHITE), (4, 5))

    def test__create_copy_is_independent(self):
        self.game.place_black(1, 1)
        copied_game = self.game.create_copy()

        self.assertIsNot(copied_game.board, self.game.board)
        self.assertIsNot(copied_game.gm, self.game.gm)
        self.assertIsNot(copied_game.gm.board, self.game.gm.board)

        copied_game.place_black(2, 2)

        self.assertEqual(self.game.board[2, 2], Stone.EMPTY)
        self.assertEqual(copied_game.board[2, 2], Stone.BLACK)

    def test__capture1(self):
        capture1(self.game)
        self.assertEqual(self.game.board[4, 4], Stone.EMPTY)
        self.assertEqual(self.game.board[4, 3], Stone.WHITE)
        self.assertEqual(self.game.board[3, 4], Stone.WHITE)
        self.assertEqual(self.game.board[5, 4], Stone.WHITE)
        self.assertEqual(self.game.board[4, 5], Stone.WHITE)
        self.assertEqual(self.game.num_black_captured, 1)

    def test__capture2(self):
        capture2(self.game)
        self.assertFalse(np.any(self.game.board == Stone.BLACK))
        self.assertEqual(self.game.board[2, 4], Stone.WHITE)
        self.assertEqual(self.game.board[3, 3], Stone.WHITE)
        self.assertEqual(self.game.board[4, 2], Stone.WHITE)
        self.assertEqual(self.game.board[5, 3], Stone.WHITE)
        self.assertEqual(self.game.board[5, 4], Stone.WHITE)
        self.assertEqual(self.game.board[4, 5], Stone.WHITE)
        self.assertEqual(self.game.board[3, 5], Stone.WHITE)
        self.assertEqual(self.game.num_black_captured, 3)

    def test__capture3(self):
        capture3(self.game)
        self.assertFalse(np.any(self.game.board == Stone.BLACK))
        self.assertEqual(self.game.board[4, 5], Stone.WHITE)
        self.assertEqual(self.game.board[4, 3], Stone.WHITE)
        self.assertEqual(self.game.board[3, 4], Stone.WHITE)
        self.assertEqual(self.game.board[3, 3], Stone.WHITE)
        self.assertEqual(self.game.board[5, 5], Stone.WHITE)
        self.assertEqual(self.game.board[5, 4], Stone.WHITE)
        self.assertEqual(self.game.num_black_captured, 1)

    def test__self_destruct1(self):
        self_destruct1(self.game)
        self.assertEqual(self.game.board[4, 4], Stone.EMPTY)
        self.assertEqual(self.game.board[4, 3], Stone.WHITE)
        self.assertEqual(self.game.board[3, 4], Stone.WHITE)
        self.assertEqual(self.game.board[5, 4], Stone.WHITE)
        self.assertEqual(self.game.board[4, 5], Stone.WHITE)
        self.assertEqual(self.game.num_black_captured, 1)

    def test__self_destruct2(self):
        self_destruct2(self.game)
        self.assertFalse(np.any(self.game.board == Stone.BLACK))
        self.assertEqual(self.game.board[2, 4], Stone.WHITE)
        self.assertEqual(self.game.board[3, 3], Stone.WHITE)
        self.assertEqual(self.game.board[4, 2], Stone.WHITE)
        self.assertEqual(self.game.board[5, 3], Stone.WHITE)
        self.assertEqual(self.game.board[5, 4], Stone.WHITE)
        self.assertEqual(self.game.board[4, 5], Stone.WHITE)
        self.assertEqual(self.game.board[3, 5], Stone.WHITE)
        self.assertEqual(self.game.num_black_captured, 3)

    def test__self_destruct3(self):
        self_destruct3(self.game)

        for y, x in [(2, 2), (2, 3), (2, 4), (3, 4), (3, 3), (4, 4), (4, 3), (4, 2), (3, 2)]:
            self.assertEqual(self.game.board[y, x], Stone.EMPTY)

        for y, x in [(1, 1), (1, 2), (1, 3), (1, 4), (1, 5),
                     (2, 5), (3, 5), (4, 5), (5, 5),
                     (5, 4), (5, 3), (5, 2), (5, 1),
                     (4, 1), (3, 1), (2, 1)]:
            self.assertEqual(self.game.board[y, x], Stone.WHITE)
        self.assertEqual(self.game.num_black_captured, 9)


class TestScore(unittest.TestCase):
    '''
    Test case for score tallying
    '''
    def setUp(self):
        self.black_stone = 'b'
        self.white_Stone = 'w'
        self.board_size = 7

        configs = {'black_stone': self.black_stone,
                   'white_stone': self.white_Stone,
                   'board_size': self.board_size,
                   'enable_self_destruct': False
        }

        self.game = Game(configs)

    def test__capture1(self):
        capture1(self.game)
        scores = self.game.get_scores()
        self.assertEqual(scores[Stone.BLACK], 0)
        self.assertEqual(scores[Stone.WHITE], 49)

    def test__capture2(self):
        capture2(self.game)
        scores = self.game.get_scores()
        self.assertEqual(scores[Stone.BLACK], 0)
        self.assertEqual(scores[Stone.WHITE], 49)

    def test__capture3(self):
        capture3(self.game)
        scores = self.game.get_scores()
        self.assertEqual(scores[Stone.BLACK], 0)
        self.assertEqual(scores[Stone.WHITE], 49)

    def test__neutral(self):
        capture2(self.game)
        self.game.place_black(1, 1)
        scores = self.game.get_scores()
        self.assertEqual(scores[Stone.BLACK], 1)
        self.assertEqual(scores[Stone.WHITE], 10)

    def test__area_scoring(self):
        self.game = Game({'black_stone': 'b',
                          'white_stone': 'w',
                          'board_size': 3,
                          'enable_self_destruct': False})
        self.game.place_black(1, 1)
        scores = self.game.get_scores()
        self.assertEqual(scores[Stone.BLACK], 9)
        self.assertEqual(scores[Stone.WHITE], 0)


class TestLegalMoves(unittest.TestCase):
    def setUp(self):
        self.game = Game({
            'black_stone': 'b',
            'white_stone': 'w',
            'board_size': 5,
            'enable_self_destruct': False,
            'games': 1,
        })

    def test_empty_board_moves_are_checked_without_simulating(self):
        expected = [f'{y} {x}' for y in range(5) for x in range(5)]
        with patch.object(self.game, 'create_copy',
                          side_effect=AssertionError('unexpected copy')), \
                patch.object(self.game, '_place_stone',
                             side_effect=AssertionError('unexpected simulation')):
            self.assertEqual(self.game.get_legal_moves(Stone.BLACK), expected)

    def test_suicide_is_not_legal(self):
        for y, x in ((0, 1), (2, 1), (1, 0), (1, 2)):
            self.game.place_white(y, x)

        self.assertNotIn('1 1', self.game.get_legal_moves(Stone.BLACK))

    def test_capture_is_legal(self):
        for y, x in ((0, 1), (2, 1), (1, 2)):
            self.game.place_black(y, x)
        self.game.place_white(1, 1)

        self.assertIn('1 0', self.game.get_legal_moves(Stone.BLACK))

    def test_ko_recapture_is_not_legal(self):
        moves = (
            (Stone.BLACK, 2, 2),
            (Stone.BLACK, 3, 1),
            (Stone.BLACK, 4, 2),
            (Stone.WHITE, 2, 3),
            (Stone.WHITE, 3, 4),
            (Stone.WHITE, 4, 3),
            (Stone.BLACK, 3, 3),
            (Stone.WHITE, 3, 2),
        )
        for stone, y, x in moves:
            if stone == Stone.BLACK:
                self.game.place_black(y, x)
            else:
                self.game.place_white(y, x)

        self.assertNotIn('3 3', self.game.get_legal_moves(Stone.BLACK))
