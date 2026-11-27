"""Controls that ensure the replay rejects damaged evidence."""

from struct import pack
import unittest

from verify_circulant import verify
from verify_extremal import verify_independence_at_most


class CensusReplayTest(unittest.TestCase):
    def setUp(self):
        self.words = [0b0010101, 0b0001011, 0b0000111, (1 << 63) | 0b1111]

    def replay(self):
        return verify(7, 3, pack("<4Q", *self.words))

    def test_complete_census(self):
        self.assertEqual(self.replay()["records"], {"free_set": 3, "k4": 1})

    def test_false_clique(self):
        self.words[0] = (1 << 63) | 0b1111
        with self.assertRaisesRegex(ValueError, "false K4"):
            self.replay()

    def test_lone_edge(self):
        self.words[0] = 0b111
        with self.assertRaisesRegex(ValueError, "lone edge"):
            self.replay()

    def test_triangle(self):
        self.words[1] = 0b111
        with self.assertRaisesRegex(ValueError, "triangle"):
            self.replay()

    def test_unresolved_stays_unresolved(self):
        self.words[0] = 0
        self.assertEqual(self.replay()["unresolved_masks"], [1])

    def test_missing_record(self):
        with self.assertRaisesRegex(ValueError, "expected exactly 4 records"):
            verify(7, 3, pack("<3Q", *self.words[:3]))

    def test_upper_bound(self):
        self.assertGreater(verify_independence_at_most(7, 1, 3), 0)
        with self.assertRaisesRegex(ValueError, "independent set larger"):
            verify_independence_at_most(7, 1, 2)
        with self.assertRaisesRegex(ValueError, "has a triangle"):
            verify_independence_at_most(7, 3, 3)


if __name__ == "__main__":
    unittest.main()
