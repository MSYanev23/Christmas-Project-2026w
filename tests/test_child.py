"""Tests for the Child class (encapsulation and validation)."""

import unittest

from models.child import Child
from models.gift import Book, Sweet, Toy


class ChildTests(unittest.TestCase):
    def setUp(self):
        self.child = Child(1, "Мария", 6, "София")

    def test_age_must_be_between_1_and_14(self):
        for bad_age in [0, 15, -3, 3.5, "abc"]:
            with self.assertRaises(ValueError):
                Child(2, "Иван", bad_age, "Варна")
        self.assertEqual(Child(2, "Иван", "14", "Варна").age, 14)

    def test_name_cannot_be_empty(self):
        with self.assertRaises(ValueError):
            Child(2, "  ", 5, "Варна")

    def test_behavior_changes_only_through_deeds(self):
        self.assertTrue(self.child.is_nice)
        self.child.add_bad_deed()
        self.assertEqual(self.child.behavior, -1)
        self.assertFalse(self.child.is_nice)
        self.child.add_good_deed()
        self.assertTrue(self.child.is_nice)
        with self.assertRaises(AttributeError):
            self.child.behavior = 100

    def test_at_most_three_wishes(self):
        for gift_id in range(1, 4):
            self.child.add_wish(Sweet(gift_id, f"Бонбон {gift_id}", 1, 10))
        with self.assertRaises(ValueError):
            self.child.add_wish(Sweet(4, "Бонбон 4", 1, 10))
        self.assertEqual(len(self.child.wishes), 3)

    def test_toy_for_older_children_is_refused(self):
        with self.assertRaises(ValueError):
            self.child.add_wish(Toy(1, "Дрон", 90, 12))
        self.assertEqual(self.child.wishes, [])

    def test_same_gift_cannot_be_wished_twice(self):
        book = Book(1, "Приказки", 15, 200)
        self.child.add_wish(book)
        with self.assertRaises(ValueError):
            self.child.add_wish(book)

    def test_wishes_returns_a_copy(self):
        self.child.add_wish(Book(1, "Приказки", 15, 200))
        self.child.wishes.clear()
        self.assertEqual(len(self.child.wishes), 1)

    def test_to_dict_saves_wishes_as_ids(self):
        self.child.add_wish(Book(7, "Приказки", 15, 200))
        self.assertEqual(self.child.to_dict()["wishes"], [7])


if __name__ == "__main__":
    unittest.main()
