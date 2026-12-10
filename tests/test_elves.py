"""Tests for the elves and how the workshop shares out the work."""

import unittest

from models.elf import Elf, HelperElf
from models.gift import Book, Coal, Sweet, Toy
from models.workshop import Workshop


class ElfTests(unittest.TestCase):
    def test_specialist_only_makes_its_specialty(self):
        elf = Elf("Тинка", "Играчка")
        self.assertTrue(elf.can_make(Toy(1, "Влакче", 30, 3)))
        self.assertFalse(elf.can_make(Book(2, "Приказки", 15, 200)))

    def test_helper_makes_everything(self):
        helper = HelperElf("Сръчко")
        self.assertTrue(helper.can_make(Coal()))
        self.assertTrue(helper.can_make(Toy(1, "Влакче", 30, 3)))

    def test_hours_and_tasks(self):
        elf = Elf("Книжко", "Книга")
        elf.assign(Book(1, "А", 10, 250))    # 3 h
        elf.assign(Book(2, "Б", 10, 50))     # 1 h
        self.assertEqual(elf.hours, 4)
        self.assertEqual(elf.task_count, 2)
        elf.tasks.clear()                    # only a copy
        self.assertEqual(elf.task_count, 2)

    def test_workshop_shares_out_the_gifts(self):
        gifts = [Toy(1, "Влакче", 30, 3), Toy(2, "Мече", 20, 1),
                 Book(3, "Приказки", 15, 200), Sweet(4, "Шоколад", 4, 100),
                 Coal()]
        elves = Workshop.assign_to_elves(gifts)
        counts = {elf.name: elf.task_count for elf in elves}
        self.assertEqual(counts,
                         {"Тинка": 2, "Книжко": 1, "Медко": 1, "Сръчко": 1})
        self.assertEqual(elves[-1].tasks[0].category(), "Въглен")


if __name__ == "__main__":
    unittest.main()
