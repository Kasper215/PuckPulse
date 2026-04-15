import unittest
from src.domain.entities.player import Player

class TestPlayer(unittest.TestCase):
    def setUp(self):
        self.player = Player("1", "Test Player", 25, "Forward", 99)

    def test_get_info(self):
        info = self.player.get_info()
        self.assertIn("Test Player", info)
        self.assertIn("#99", info)

    def test_initial_stats(self):
        stats = self.player.get_stats()
        self.assertEqual(stats["goals"], 0)
        self.assertEqual(stats["points"], 0)

    def test_update_stats(self):
        self.player.update_stats({"goals": 5, "assists": 3})
        stats = self.player.get_stats()
        self.assertEqual(stats["goals"], 5)
        self.assertEqual(stats["points"], 8)

if __name__ == "__main__":
    unittest.main()
