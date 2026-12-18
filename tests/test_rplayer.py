import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

from src.Rplayer import BASELINE_WEIGHTS, Rplayer
from src.game import Game
from src.utils import Stone


class SearchState:
    def __init__(self, name, score=None, children=None):
        self.name = name
        self.score = score
        self.children = children or {}


class SearchBoard:
    def __init__(self, state, calls):
        self.state = state
        self.calls = calls

    def get_legal_moves(self, team):
        self.calls.append((self.state.name, team))
        return [f'0 {x}' for x in self.state.children.get(team, {})]

    def create_copy(self):
        return SearchBoard(self.state, self.calls)

    def _place_stone(self, team, y, x):
        self.state = self.state.children[team][x]


class RolloutGame:
    def __init__(self, moves=0, passes=0, history=None):
        self.board_size = 2
        self.moves = moves
        self.passes = passes
        self.history = history if history is not None else []

    def is_over(self):
        return self.passes >= 2

    def get_legal_moves(self, team):
        return ['0 0'] if self.moves < 2 else []

    def create_copy(self):
        return RolloutGame(self.moves, self.passes, self.history)

    def _place_stone(self, team, y, x):
        self.history.append(team)
        self.moves += 1
        self.passes = 0

    def pass_turn(self):
        self.passes += 1

    def get_scores(self):
        return {Stone.BLACK: 10, Stone.WHITE: 0}


class TestRplayerSearch(unittest.TestCase):
    def setUp(self):
        self.player = Rplayer(2, Stone.BLACK)
        self.evaluated = []

        def value(board, printed):
            self.evaluated.append(board.state.name)
            return board.state.score

        self.player.value = value

    def test_get_score_searches_the_opponents_turn(self):
        states = SearchState(
            'position',
            children={
                Stone.WHITE: {
                    0: SearchState('lower score', score=3),
                    1: SearchState('higher score', score=9),
                }
            },
        )
        calls = []
        board = SearchBoard(states, calls)

        self.assertEqual(self.player.get_score(board, 2, float('-inf'), float('inf')), 3)
        self.assertEqual(calls, [('position', Stone.WHITE)])

    def test_get_score_prunes_when_alpha_equals_beta(self):
        first_min = SearchState(
            'first branch',
            children={
                Stone.WHITE: {
                    0: SearchState('first 5', score=5),
                    1: SearchState('first 6', score=6),
                }
            },
        )
        second_min = SearchState(
            'second branch',
            children={
                Stone.WHITE: {
                    0: SearchState('second 5', score=5),
                    1: SearchState('pruned 100', score=100),
                }
            },
        )
        root = SearchState(
            'root',
            children={Stone.BLACK: {0: first_min, 1: second_min}},
        )
        board = SearchBoard(root, [])

        with patch('src.Rplayer.random.shuffle', side_effect=lambda moves: None):
            score = self.player.get_score(board, 3, float('-inf'), float('inf'))

        self.assertEqual(score, 5)
        self.assertEqual(self.evaluated, ['first 5', 'first 6', 'second 5'])

    def test_get_move_passes_when_there_are_no_legal_moves(self):
        board = SearchBoard(SearchState('position'), [])

        self.assertEqual(self.player.get_move(board), 'pass')

    def test_complexity_three_keeps_the_existing_baseline_weights(self):
        player = Rplayer(3, Stone.BLACK)

        self.assertEqual(player.weights, BASELINE_WEIGHTS)

    def test_complexity_four_loads_the_latest_weights_row(self):
        with tempfile.TemporaryDirectory() as directory:
            weights_path = Path(directory) / 'weights.csv'
            weights_path.write_text(
                '1,2,3,4,5,6,7,8,9\n'
                '9,8,7,6,5,4,3,2,1\n',
                encoding='utf-8',
            )
            with patch('src.Rplayer.WEIGHTS_PATH', weights_path):
                player = Rplayer(4, Stone.BLACK)

        self.assertEqual(player.weights, (9, 8, 7, 6, 5, 4, 3, 2, 1))

    def test_complexity_four_loads_team_specific_weights(self):
        with tempfile.TemporaryDirectory() as directory:
            weights_path = Path(directory) / 'weights.csv'
            weights_path.write_text('0,0,0,0,0,0,0,0,0\n', encoding='utf-8')
            weights_path.with_name('weights_black.csv').write_text(
                '1,2,3,4,5,6,7,8,9\n', encoding='utf-8'
            )
            weights_path.with_name('weights_white.csv').write_text(
                '9,8,7,6,5,4,3,2,1\n', encoding='utf-8'
            )
            with patch('src.Rplayer.WEIGHTS_PATH', weights_path):
                black_player = Rplayer(4, Stone.BLACK)
                white_player = Rplayer(4, Stone.WHITE)

        self.assertEqual(black_player.weights, (1, 2, 3, 4, 5, 6, 7, 8, 9))
        self.assertEqual(white_player.weights, (9, 8, 7, 6, 5, 4, 3, 2, 1))

    def test_complexity_four_falls_back_to_shared_weights_if_personal_file_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            weights_path = Path(directory) / 'weights.csv'
            weights_path.write_text('1,2,3,4,5,6,7,8,9\n', encoding='utf-8')
            with patch('src.Rplayer.WEIGHTS_PATH', weights_path):
                player = Rplayer(4, Stone.BLACK)

        self.assertEqual(player.weights, (1, 2, 3, 4, 5, 6, 7, 8, 9))

    def test_complexity_four_rejects_malformed_weights(self):
        with tempfile.TemporaryDirectory() as directory:
            weights_path = Path(directory) / 'weights.csv'
            weights_path.write_text('1,2,3\n', encoding='utf-8')
            with patch('src.Rplayer.WEIGHTS_PATH', weights_path):
                with self.assertRaisesRegex(ValueError, 'expected 9 weights'):
                    Rplayer(4, Stone.BLACK)

    def test_play_out_alternates_colors_and_ends_after_two_passes(self):
        game = RolloutGame()

        self.assertEqual(self.player.play_out(game, 0, True), 1)
        self.assertEqual(game.history, [Stone.WHITE, Stone.BLACK])

    def test_random_move_samples_only_legal_coordinates(self):
        game = Game({
            'black_stone': 'b',
            'white_stone': 'w',
            'board_size': 2,
            'enable_self_destruct': False,
            'games': 1,
        })
        with patch.object(game, 'get_legal_moves', return_value=['0 0']):
            with patch('src.game.random.choice', return_value='0 0'):
                self.assertEqual(game.random_move(Stone.BLACK), (0, 0))

    def test_random_move_reports_when_no_moves_are_legal(self):
        game = Game({
            'black_stone': 'b',
            'white_stone': 'w',
            'board_size': 2,
            'enable_self_destruct': False,
            'games': 1,
        })
        with patch.object(game, 'get_legal_moves', return_value=[]):
            with self.assertRaisesRegex(ValueError, 'No legal moves'):
                game.random_move(Stone.BLACK)


if __name__ == '__main__':
    unittest.main()
