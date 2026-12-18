import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main


class TestWeightMutation(unittest.TestCase):
    def test_winner_is_archived_and_personal_files_are_replaced_with_candidates(self):
        with tempfile.TemporaryDirectory() as directory:
            weights_path = Path(directory) / 'weights.csv'
            weights_path.write_text('1,2,3,4,5,6,7,8,9\n', encoding='utf-8')
            black_path = weights_path.with_name('weights_black.csv')
            white_path = weights_path.with_name('weights_white.csv')
            black_path.write_text('old,extra,data\n', encoding='utf-8')
            white_path.write_text('old,extra,data\n', encoding='utf-8')

            with patch.object(main, 'WEIGHTS_PATH', weights_path), \
                    patch('src.Rplayer.WEIGHTS_PATH', weights_path), \
                    patch.object(main.random, 'randrange', side_effect=(0, 1)), \
                    patch.object(main.random, 'choice', side_effect=(1, -1)):
                with patch.object(main, 'Rplayer') as player_class:
                    player_class.side_effect = lambda _complexity, team: type(
                        'Player', (), {
                            'weights': (1, 2, 3, 4, 5, 6, 7, 8, 9)
                            if team == main.Stone.BLACK
                            else (9, 8, 7, 6, 5, 4, 3, 2, 1)
                        }
                    )()
                    main._save_training_results(2, 1)

            with weights_path.open(newline='') as weights_file:
                shared_rows = list(csv.reader(weights_file))
            with black_path.open(newline='') as weights_file:
                black_rows = list(csv.reader(weights_file))
            with white_path.open(newline='') as weights_file:
                white_rows = list(csv.reader(weights_file))

        self.assertEqual(shared_rows[-1], ['1', '2', '3', '4', '5', '6', '7', '8', '9'])
        self.assertEqual(black_rows, [['2', '2', '3', '4', '5', '6', '7', '8', '9']])
        self.assertEqual(white_rows, [['9', '7', '7', '6', '5', '4', '3', '2', '1']])


if __name__ == '__main__':
    unittest.main()
