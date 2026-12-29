import unittest
from unittest.mock import MagicMock

from goban.engine import GnuGo


def _make_engine():
    engine = GnuGo.__new__(GnuGo)
    engine.process = MagicMock()
    engine.process.poll.return_value = None
    return engine


class TestGnuGo(unittest.TestCase):
    def test_coordinate_and_parse_roundtrip(self):
        engine = _make_engine()
        self.assertEqual(engine.coordinate(0, 0), "A19")
        self.assertEqual(engine.coordinate(8, 9), "J10")  # skips 'I'
        self.assertEqual(engine.coordinate(18, 18), "T1")

        self.assertEqual(engine.parse_coordinate("A19"), (0, 0))
        self.assertEqual(engine.parse_coordinate("j10"), (8, 9))
        self.assertEqual(engine.parse_coordinate("T1"), (18, 18))

    def test_parse_coordinate_invalid_inputs(self):
        engine = _make_engine()
        for bad in ("", "PASS", "RESIGN", "? illegal move", "I10", "Z5", "A0", "A20", "A", "Axx"):
            self.assertIsNone(engine.parse_coordinate(bad), f"Expected None for {bad!r}")

    def test_genmove_handles_error_response(self):
        engine = _make_engine()
        engine.send = MagicMock(return_value=["? invalid color"])
        self.assertIsNone(engine.genmove("black"))

        engine.send = MagicMock(return_value=["= D4"])
        self.assertEqual(engine.genmove("black"), "D4")

    def test_set_handicap_handles_error_and_coords(self):
        engine = _make_engine()
        engine.send = MagicMock(return_value=["? board not empty"])
        self.assertEqual(engine.set_handicap(2), [])

        engine.send = MagicMock(return_value=["= D4 Q16"])
        self.assertEqual(engine.set_handicap(2), [(3, 15), (15, 3)])

    def test_get_final_score_and_territory_handle_errors(self):
        engine = _make_engine()
        engine.send = MagicMock(return_value=["? cannot score"])
        self.assertEqual(engine.get_final_score(), "Unknown")
        self.assertEqual(engine.get_territory("black"), [])

        engine.send = MagicMock(return_value=["= B+2.5"])
        self.assertEqual(engine.get_final_score(), "B+2.5")

    def test_close_sends_quit_and_waits(self):
        engine = _make_engine()
        engine.send = MagicMock()
        engine.close()
        engine.send.assert_called_once_with("quit")
        engine.process.wait.assert_called_once_with(timeout=1.0)


if __name__ == "__main__":
    unittest.main()
