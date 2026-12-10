"""Tests for the Sleigh class and the gift weights (polymorphism)."""

import unittest

from models.gift import Book, Coal, Sweet, Toy
from models.sleigh import Sleigh


class SleighTests(unittest.TestCase):
    def test_each_kind_has_its_own_weight(self):
        self.assertEqual(Toy(1, "Влакче", 30, 3).weight(), 1)
        self.assertEqual(Book(2, "Приказки", 15, 250).weight(), 0.5)
        self.assertEqual(Sweet(3, "Шоколад", 4, 200).weight(), 0.2)
        self.assertEqual(Coal().weight(), 0.5)

    def test_max_load_must_be_positive(self):
        with self.assertRaises(ValueError):
            Sleigh(0)
        with self.assertRaises(ValueError):
            Sleigh("abc")

    def test_sleigh_refuses_gifts_over_capacity(self):
        sleigh = Sleigh(2)
        sleigh.add(Toy(1, "Влакче", 30, 3))           # 1 kg
        sleigh.add(Book(2, "Приказки", 15, 500))      # 1 kg -> exactly full
        with self.assertRaises(ValueError):
            sleigh.add(Sweet(3, "Шоколад", 4, 100))   # 0.1 kg too much
        self.assertEqual(sleigh.total_kg, 2)
        self.assertEqual(sleigh.free_kg, 0)
        self.assertEqual(len(sleigh.load), 2)

    def test_load_returns_a_copy(self):
        sleigh = Sleigh(5)
        sleigh.add(Coal())
        sleigh.load.clear()
        self.assertEqual(len(sleigh.load), 1)


if __name__ == "__main__":
    unittest.main()
