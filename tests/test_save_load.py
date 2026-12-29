import os
import shutil
import tempfile
import unittest
from unittest.mock import patch, MagicMock

import goban.main
from goban.board import Board


class TestSaveLoad(unittest.TestCase):
    def setUp(self):
        # Create a temporary directory for saving and loading
        self.test_dir = tempfile.TemporaryDirectory()
        self.legacy_dir = tempfile.TemporaryDirectory()
        
        # Backup original constants from goban.main
        self.original_user_data_dir = goban.main.USER_DATA_DIR
        self.original_save_file = goban.main.SAVE_FILE
        self.original_legacy_save_file = goban.main.LEGACY_SAVE_FILE
        
        # Override constants in goban.main for the test
        goban.main.USER_DATA_DIR = self.test_dir.name
        goban.main.SAVE_FILE = os.path.join(self.test_dir.name, "savegame.json")
        goban.main.LEGACY_SAVE_FILE = os.path.join(self.legacy_dir.name, "savegame.json")

    def tearDown(self):
        # Restore original constants
        goban.main.USER_DATA_DIR = self.original_user_data_dir
        goban.main.SAVE_FILE = self.original_save_file
        goban.main.LEGACY_SAVE_FILE = self.original_legacy_save_file
        
        # Clean up temporary directories
        self.test_dir.cleanup()
        self.legacy_dir.cleanup()

    def test_save_and_load_game(self):
        # Setup board and test data
        board = Board()
        board.place(3, 3, Board.BLACK)
        board.black_captured = 2
        
        moves = [("black", "D4")]
        turn = Board.WHITE
        game_over = False
        consecutive_passes = 0
        cursor = (9, 9)
        history = [{"board_state": board.save_state(), "turn": Board.WHITE}]
        history_move_counts = [0]
        player_color = "black"
        handicap = 2

        # Save game
        goban.main.save_game(
            board, moves, turn, game_over, consecutive_passes, cursor, history,
            player_color, handicap, history_move_counts=history_move_counts,
        )

        # Verify file is created in the mocked SAVE_FILE path
        self.assertTrue(os.path.exists(goban.main.SAVE_FILE))

        # Load game
        loaded = goban.main.load_game()
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded["moves"], [["black", "D4"]])
        self.assertEqual(loaded["turn"], turn)
        self.assertEqual(loaded["game_over"], game_over)
        self.assertEqual(loaded["consecutive_passes"], consecutive_passes)
        self.assertEqual(tuple(loaded["cursor"]), cursor)
        self.assertEqual(loaded["history"], history)
        self.assertEqual(loaded["history_move_counts"], history_move_counts)
        self.assertEqual(loaded["player_color"], player_color)
        self.assertEqual(loaded["handicap"], handicap)

    def test_migration_of_legacy_save_file(self):
        # 1. Write dummy data to the legacy save file path
        legacy_data = {
            "board_state": {},
            "moves": [["black", "E4"]],
            "turn": 2,
            "game_over": False,
            "consecutive_passes": 0,
            "cursor": [3, 3],
            "history": [],
        }

        os.makedirs(os.path.dirname(goban.main.LEGACY_SAVE_FILE), exist_ok=True)
        import json
        with open(goban.main.LEGACY_SAVE_FILE, "w") as f:
            json.dump(legacy_data, f)

        # Ensure the new save file does NOT exist
        if os.path.exists(goban.main.SAVE_FILE):
            os.remove(goban.main.SAVE_FILE)

        # Call real migration function
        goban.main.migrate_legacy_save()

        # Verify the file has been migrated from legacy path to the new path
        self.assertTrue(os.path.exists(goban.main.SAVE_FILE))
        self.assertFalse(os.path.exists(goban.main.LEGACY_SAVE_FILE))

        # Load the migrated game and verify content
        loaded = goban.main.load_game()
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded["moves"], [["black", "E4"]])

    def test_count_trailing_passes(self):
        self.assertEqual(goban.main._count_trailing_passes([]), 0)
        self.assertEqual(goban.main._count_trailing_passes([("black", "D4")]), 0)
        self.assertEqual(
            goban.main._count_trailing_passes([("black", "D4"), ("white", "PASS")]), 1
        )
        self.assertEqual(
            goban.main._count_trailing_passes(
                [("black", "D4"), ("white", "PASS"), ("black", "PASS")]
            ),
            2,
        )
