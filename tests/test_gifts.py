"""Tests for the gift classes (abstraction, inheritance, polymorphism)."""

import unittest

from models.gift import GIFT_TYPES, Book, Coal, Gift, Puzzle, Sweet, Toy


class GiftTests(unittest.TestCase):
    def test_gift_is_abstract(self):
        with self.assertRaises(TypeError):
            Gift(1, "Нещо", 5)

    def test_each_kind_has_its_own_category_and_time(self):
        self.assertEqual(Toy(1, "Влакче", 30, 3).category(), "Играчка")
        self.assertEqual(Toy(1, "Влакче", 30, 3).production_time(), 3)
        self.assertEqual(Book(2, "Приказки", 15, 250).category(), "Книга")
        self.assertEqual(Book(2, "Приказки", 15, 250).production_time(), 3)
        self.assertEqual(Sweet(3, "Шоколад", 4, 100).category(), "Сладкиш")
        self.assertEqual(Sweet(3, "Шоколад", 4, 100).production_time(), 0.5)
        self.assertEqual(Coal().category(), "Въглен")
        self.assertEqual(Coal().production_time(), 0.1)
        self.assertEqual(Coal().price, 0)

    def test_puzzle_is_a_new_kind_of_gift(self):
        puzzle = Puzzle(4, "Карта на света", 25, 1000)
        self.assertEqual(puzzle.category(), "Пъзел")
        self.assertEqual(puzzle.production_time(), 3)
        self.assertEqual(puzzle.weight(), 1)
        self.assertIs(GIFT_TYPES["Пъзел"], Puzzle)
        with self.assertRaises(ValueError):
            Puzzle(5, "Пъзел", 10, 0)

    def test_each_kind_has_its_own_details(self):
        self.assertEqual(Toy(1, "Дрон", 120, 12).details(), "от 12 години")
        self.assertEqual(Toy(1, "Мече", 22, 1).details(), "за всяка възраст")
        self.assertEqual(Book(2, "Приказки", 15, 320).details(),
                         "320 страници")
        self.assertEqual(Sweet(3, "Меденки", 9, 400).details(), "400 грама")
        self.assertEqual(Puzzle(4, "Карта", 25, 1000).details(), "1000 части")
        self.assertEqual(Coal().details(), "")     # from the base class

    def test_describe_and_str(self):
        toy = Toy(1, "Влакче", 30, 3)
        self.assertEqual(toy.describe(), "Влакче (Играчка) – 3 ч.")
        self.assertEqual(str(toy), toy.describe())

    def test_price_cannot_be_negative(self):
        with self.assertRaises(ValueError):
            Toy(1, "Топка", -1, 3)
        toy = Toy(1, "Топка", 10, 3)
        with self.assertRaises(ValueError):
            toy.price = -5
        self.assertEqual(toy.price, 10)

    def test_invalid_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            Book(1, "   ", 10, 100)          # empty name
        with self.assertRaises(ValueError):
            Book(1, "Книга", 10, 0)          # 0 pages
        with self.assertRaises(ValueError):
            Book(1, "Книга", "abc", 100)     # price is not a number
        with self.assertRaises(ValueError):
            Sweet(1, "Бонбон", 1, -10)       # negative weight
        with self.assertRaises(ValueError):
            Toy(1, "Кола", 10, -1)           # negative min age

    def test_age_limit_only_for_toys(self):
        self.assertFalse(Toy(1, "Дрон", 90, 12).is_suitable_for(8))
        self.assertTrue(Toy(1, "Дрон", 90, 12).is_suitable_for(12))
        self.assertTrue(Book(2, "Книга", 10, 100).is_suitable_for(1))

    def test_sorted_by_price(self):
        gifts = [Toy(1, "А", 30, 3), Sweet(2, "Б", 4, 100),
                 Book(3, "В", 15, 100)]
        names = [gift.name for gift in sorted(gifts)]
        self.assertEqual(names, ["Б", "В", "А"])

    def test_to_dict_and_from_dict_round_trip(self):
        for gift in [Toy(1, "Влакче", 30, 3), Book(2, "Приказки", 15.5, 250),
                     Sweet(3, "Шоколад", 4, 100), Puzzle(4, "Карта", 25, 500)]:
            data = gift.to_dict()
            copy = GIFT_TYPES[data["category"]].from_dict(data)
            self.assertEqual(copy.to_dict(), data)


if __name__ == "__main__":
    unittest.main()
