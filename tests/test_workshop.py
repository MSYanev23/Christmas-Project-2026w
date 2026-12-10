"""Tests for Workshop and JsonStorage, using a temporary data file."""

import os
import tempfile
import unittest
from datetime import date

from models.storage import JsonStorage
from models.workshop import Workshop


class WorkshopTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.temp_dir.name, "workshop.json")
        self.workshop = Workshop(JsonStorage(self.path))
        self.toy = self.workshop.add_gift(
            "Играчка", {"name": "Влакче", "price": "30", "min_age": "3"})
        self.book = self.workshop.add_gift(
            "Книга", {"name": "Приказки", "price": "15", "pages": "250"})
        self.drone = self.workshop.add_gift(
            "Играчка", {"name": "Дрон", "price": "90", "min_age": "12"})
        self.child = self.workshop.add_child("Мария", "6", "София")

    def tearDown(self):
        self.temp_dir.cleanup()

    def reload(self):
        return Workshop(JsonStorage(self.path))

    def test_missing_file_gives_empty_workshop(self):
        missing = os.path.join(self.temp_dir.name, "none.json")
        empty = Workshop(JsonStorage(missing))
        self.assertEqual(empty.children, [])
        self.assertEqual(empty.gifts, [])

    def test_ids_are_generated(self):
        self.assertEqual([gift.id for gift in self.workshop.gifts], [1, 2, 3])
        self.assertEqual(self.workshop.add_child("Иван", 9, "Варна").id, 2)

    def test_add_gift_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            self.workshop.add_gift("", {"name": "X", "price": "1"})
        with self.assertRaises(ValueError):
            # a book without pages
            self.workshop.add_gift("Книга", {"name": "X", "price": "1"})
        self.assertEqual(len(self.workshop.gifts), 3)

    def test_filter_by_category(self):
        toys = self.workshop.gifts_in_category("Играчка")
        names = [gift.name for gift in toys]
        self.assertEqual(names, ["Влакче", "Дрон"])
        self.assertEqual(len(self.workshop.gifts_in_category()), 3)
        self.assertEqual(self.workshop.gifts_in_category("Няма такава"), [])

    def test_sort_by_price(self):
        gifts = self.workshop.gifts_in_category(by_price=True)
        names = [gift.name for gift in gifts]
        self.assertEqual(names, ["Приказки", "Влакче", "Дрон"])
        toys = self.workshop.gifts_in_category("Играчка", by_price=True)
        self.assertEqual([gift.name for gift in toys], ["Влакче", "Дрон"])

    def test_extra_fields(self):
        fields = Workshop.extra_fields("Книга")
        self.assertEqual([field[0] for field in fields], ["pages"])
        self.assertEqual(Workshop.extra_fields("Няма такава"), [])

    def test_find_child(self):
        self.assertIs(self.workshop.find_child(1), self.child)
        self.assertIsNone(self.workshop.find_child(99))

    def test_record_deed(self):
        self.workshop.record_deed(self.child, "bad")
        self.assertEqual(self.child.behavior, -1)
        with self.assertRaises(ValueError):
            self.workshop.record_deed(self.child, "unknown")

    def test_bad_letter_keeps_old_wishes(self):
        self.workshop.write_letter(self.child, ["1", "2"])
        with self.assertRaises(ValueError):
            self.workshop.write_letter(self.child, ["3"])   # drone is 12+
        with self.assertRaises(ValueError):
            self.workshop.write_letter(self.child, ["99"])  # does not exist
        self.assertEqual([gift.id for gift in self.child.wishes], [1, 2])

    def test_report(self):
        self.workshop.write_letter(self.child, ["1", "2"])
        naughty = self.workshop.add_child("Иван", 9, "Варна")
        self.workshop.write_letter(naughty, ["2"])
        self.workshop.record_deed(naughty, "bad")

        report = self.workshop.report()
        self.assertEqual(report["nice"], [self.child])
        self.assertEqual(report["naughty"], [naughty])
        self.assertEqual(report["children_count"], 2)
        self.assertEqual(report["gift_count"], 3)
        self.assertEqual(report["nice_count"], 1)
        self.assertEqual(report["naughty_count"], 1)
        self.assertEqual(report["total_hours"], 6.1)     # 3 + 3 + coal 0.1
        self.assertEqual(report["total_price"], 45)      # 30 + 15 + coal 0
        self.assertEqual(report["by_category"],
                         {"Играчка": 1, "Книга": 1, "Въглен": 1})

    def test_report_loads_the_sleigh(self):
        self.workshop.write_letter(self.child, ["1", "2"])   # 1 kg + 0.5 kg
        report = self.workshop.report()
        self.assertEqual(report["sleigh"].total_kg, 1.5)
        self.assertEqual(report["left_behind"], [])

    def test_route_groups_children_by_city(self):
        self.workshop.write_letter(self.child, ["1", "2"])
        self.workshop.add_child("Иван", 9, "Варна")
        self.workshop.add_child("Ели", 4, "Бургас")
        route = self.workshop.route()
        cities = [stop["city"] for stop in route]
        self.assertEqual(cities, ["Бургас", "Варна", "София"])
        self.assertEqual(route[2]["gift_count"], 2)
        self.assertEqual(route[2]["deliveries"][0]["child"], self.child)

    def test_new_gift_kind_works_without_workshop_changes(self):
        puzzle = self.workshop.add_gift(
            "Пъзел",
            {"name": "Карта на света", "price": "25", "pieces": "1000"})
        self.workshop.write_letter(self.child, [str(puzzle.id)])
        report = self.workshop.report()
        self.assertEqual(report["by_category"], {"Пъзел": 1})
        self.assertEqual(report["total_hours"], 3)
        self.assertEqual(report["sleigh"].total_kg, 1)
        helper = report["elves"][-1]
        self.assertEqual(helper.tasks, [puzzle])     # the helper elf makes it
        saved = self.reload().find_gift(puzzle.id)
        self.assertEqual(saved.category(), "Пъзел")

    def test_data_survives_restart(self):
        self.workshop.write_letter(self.child, ["1", "2"])
        self.workshop.record_deed(self.child, "good")

        reloaded = self.reload()
        child = reloaded.find_child(1)
        self.assertEqual(child.behavior, 1)
        names = [gift.name for gift in child.wishes]
        self.assertEqual(names, ["Влакче", "Приказки"])
        self.assertIs(child.wishes[0], reloaded.find_gift(1))

    def test_broken_file_raises_value_error(self):
        with open(self.path, "w", encoding="utf-8") as file:
            file.write("{not json")
        with self.assertRaises(ValueError):
            self.reload()

    def test_advent_calendar(self):
        def states(day):
            doors = Workshop.advent_calendar(day)
            return {door["day"]: door["state"] for door in doors}

        december_10 = states(date(2026, 12, 10))
        self.assertEqual(len(december_10), 25)
        self.assertEqual(december_10[9], "open")
        self.assertEqual(december_10[10], "today")
        self.assertEqual(december_10[11], "closed")
        self.assertEqual(set(states(date(2026, 11, 30)).values()), {"closed"})
        self.assertEqual(states(date(2026, 12, 25))[25], "today")
        self.assertEqual(set(states(date(2026, 12, 27)).values()), {"open"})

    def test_closed_doors_say_when_they_open(self):
        doors = Workshop.advent_calendar(date(2026, 12, 10))
        waits = {door["day"]: door.get("wait") for door in doors}
        self.assertEqual(waits[11], 1)
        self.assertEqual(waits[25], 15)
        self.assertIsNone(waits[9])            # open doors do not wait

    def test_workshop_news_tells_the_story_of_december(self):
        self.workshop.write_letter(self.child, [str(self.toy.id)])
        naughty = self.workshop.add_child("Стефан", "8", "Варна")
        self.workshop.record_deed(naughty, "bad")
        news = self.workshop.workshop_news()
        self.assertEqual(len(news), 25)
        self.assertEqual(news[0], "Пристигна писмото на Мария от София.")
        self.assertIn("Тинка прави подарък за Мария: Влакче.", news)
        self.assertIn("Стефан ще получи въглен (поведение: -1).", news)
        self.assertEqual(news[23], "Маршрутът е готов: Варна, София.")
        self.assertTrue(news[24].startswith("Весела Коледа!"))

    def test_advent_diary_shows_open_days_newest_first(self):
        diary = self.workshop.advent_diary(date(2026, 12, 3))
        self.assertEqual([entry["day"] for entry in diary], [3, 2, 1])
        self.assertTrue(diary[0]["is_today"])
        self.assertFalse(diary[1]["is_today"])
        self.assertEqual(self.workshop.advent_diary(date(2026, 11, 30)), [])
        self.assertEqual(len(self.workshop.advent_diary(date(2026, 12, 28))),
                         25)

    def test_days_until_christmas(self):
        days = Workshop.days_until_christmas
        self.assertEqual(days(date(2026, 12, 10)), 15)
        self.assertEqual(days(date(2026, 12, 25)), 0)
        self.assertEqual(days(date(2026, 12, 26)), 364)


if __name__ == "__main__":
    unittest.main()
