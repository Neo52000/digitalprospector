import unittest
from qualification import score
class ScoreTests(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(score({"activity":"47.62Z","city":"Chaumont"},"47.62z","chaumont")[0],100)
    def test_empty(self):
        self.assertEqual(score({})[0],0)
    def test_partial(self):
        self.assertEqual(score({"city":"Chaumont"},"47.62Z","Chaumont")[0],40)
