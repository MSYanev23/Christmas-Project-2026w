"""Workshop: the heart of the application - all business logic lives here.

OOP principles shown here:
- Abstraction: controllers just call methods like workshop.add_child() or
  workshop.report(); they do not know how ids are generated, how the
  report is calculated or how the data is saved.
- Encapsulation: the lists of children and gifts and the storage object
  are private; outside code gets copies of the lists.
- Polymorphism: report() and gifts_for() work with any kind of gift by
  calling the same methods (category(), production_time(), price).
"""

from datetime import date

from models.child import Child
from models.elf import Elf, HelperElf
from models.gift import GIFT_TYPES, Coal
from models.sleigh import Sleigh


def count_text(number, one, many):
    """'1 дете', '5 деца' - Bulgarian uses another word form for one."""
    return f"{number} {one if number == 1 else many}"


class Workshop:
    DEED_GOOD = "good"
    DEED_BAD = "bad"
    SLEIGH_MAX_KG = 6

    # Advent calendar: the doors are mixed up, like on a real calendar,
    # and behind every door there is a small surprise - the name of a
    # picture in static/icons.svg (day 1 = "snowman" ... day 25 = "tree").
    DOOR_ORDER = [7, 15, 1, 22, 10, 25, 18, 3, 12, 6, 20, 9, 14,
                  2, 24, 17, 11, 19, 5, 21, 8, 13, 16, 4, 23]
    DOOR_SURPRISES = ["snowman", "cookie", "reindeer", "bell", "sock",
                      "candle", "candy", "star", "mitten", "music",
                      "sleigh", "snowflake", "lollipop", "hat", "bear",
                      "book", "sparkle", "chocolate", "bow", "cupcake",
                      "house", "bauble", "cane", "mug", "tree"]

    # News for quiet days, when the workshop has less news than days.
    QUIET_DAYS = [
        "Елфите пият какао и пеят коледни песни.",
        "Елените тренират за дългия полет.",
        "Дядо Коледа проверява списъка за втори път.",
        "Сръчко смазва плъзгачите на шейната.",
        "Навън вали сняг и работилницата е затрупана.",
    ]

    def __init__(self, storage):
        self.__storage = storage
        self.__children, self.__gifts = storage.load()

    # ----- read access -------------------------------------------------

    @property
    def children(self):
        return list(self.__children)

    @property
    def gifts(self):
        return list(self.__gifts)

    def find_child(self, child_id):
        """Return the child with this id, or None."""
        for child in self.__children:
            if child.id == child_id:
                return child
        return None

    def find_gift(self, gift_id):
        """Return the gift with this id, or None."""
        for gift in self.__gifts:
            if gift.id == gift_id:
                return gift
        return None

    @staticmethod
    def categories():
        """All kinds of gifts that can be added to the catalog."""
        return list(GIFT_TYPES)

    @staticmethod
    def extra_fields(category):
        """Fields specific to a gift category (empty list if unknown)."""
        gift_class = GIFT_TYPES.get(category)
        if gift_class is None:
            return []
        return gift_class.EXTRA_FIELDS

    def gifts_in_category(self, category=None, by_price=False):
        """Catalog filtered by category; no category means all gifts.

        With by_price=True the gifts are sorted from cheapest to most
        expensive - sorted() uses Gift.__lt__ to compare them.
        """
        if category:
            gifts = [gift for gift in self.__gifts
                     if gift.category() == category]
        else:
            gifts = self.gifts
        if by_price:
            return sorted(gifts)
        return gifts

    # ----- changes (each one is saved immediately) ---------------------

    def add_child(self, name, age, city):
        """Create and save a new child. Raises ValueError on bad data."""
        child = Child(self.__next_id(self.__children), name, age, city)
        self.__children.append(child)
        self.__save()
        return child

    def add_gift(self, category, fields):
        """Create and save a new gift of the given category.

        fields is a dictionary with the form values (name, price and the
        fields specific to the category). The right class reads its own
        fields - the workshop does not need to know them.
        """
        gift_class = GIFT_TYPES.get(category)
        if gift_class is None:
            raise ValueError("Изберете вид подарък.")

        data = dict(fields.items())
        data["id"] = self.__next_id(self.__gifts)
        try:
            gift = gift_class.from_dict(data)
        except KeyError:
            raise ValueError("Попълнете всички полета на подаръка.")

        self.__gifts.append(gift)
        self.__save()
        return gift

    def record_deed(self, child, deed_type):
        """Add a good or a bad deed to the child and save."""
        if deed_type == Workshop.DEED_GOOD:
            child.add_good_deed()
        elif deed_type == Workshop.DEED_BAD:
            child.add_bad_deed()
        else:
            raise ValueError("Непознат вид дело.")
        self.__save()

    def write_letter(self, child, gift_ids):
        """Replace the child's wishes with the chosen catalog gifts.

        Either the whole letter is accepted or nothing changes: if any
        gift breaks a rule, the old wishes are restored and ValueError
        is raised.
        """
        chosen = []
        for gift_id in gift_ids:
            gift = None
            if str(gift_id).isdigit():
                gift = self.find_gift(int(gift_id))
            if gift is None:
                raise ValueError("Избраният подарък не съществува.")
            chosen.append(gift)

        old_wishes = child.wishes
        child.clear_wishes()
        try:
            for gift in chosen:
                child.add_wish(gift)     # the rules are checked here
        except ValueError:
            child.clear_wishes()
            for gift in old_wishes:
                child.add_wish(gift)
            raise
        self.__save()

    # ----- business logic ----------------------------------------------

    @staticmethod
    def gifts_for(child):
        """Nice children get their wishes, naughty ones get coal."""
        if child.is_nice:
            return child.wishes
        return [Coal()]

    def report(self):
        """Everything the elves need to know, ready for display."""
        deliveries = []
        all_gifts = []
        for child in self.__children:
            gifts = self.gifts_for(child)
            deliveries.append({"child": child, "gifts": gifts})
            all_gifts.extend(gifts)

        by_category = {}
        for gift in all_gifts:
            # Polymorphism: each class answers category() in its own way.
            category = gift.category()
            by_category[category] = by_category.get(category, 0) + 1

        sleigh, left_behind = self.load_sleigh(deliveries)

        nice = [child for child in self.__children if child.is_nice]
        naughty = [child for child in self.__children if not child.is_nice]
        return {
            "nice": nice,
            "naughty": naughty,
            "children_count": len(self.__children),
            "nice_count": len(nice),
            "naughty_count": len(naughty),
            "gift_count": len(all_gifts),
            "deliveries": deliveries,
            "total_hours": round(
                sum(gift.production_time() for gift in all_gifts), 1),
            "total_price": round(sum(gift.price for gift in all_gifts), 2),
            "by_category": by_category,
            "sleigh": sleigh,
            "left_behind": left_behind,
            "elves": self.assign_to_elves(all_gifts),
        }

    @staticmethod
    def assign_to_elves(gifts):
        """Give every gift to the first elf who can make it.

        The specialists come first; the helper elf is last and takes
        everything nobody else can make (coal, new kinds of gifts).
        """
        elves = [
            Elf("Тинка", "Играчка"),
            Elf("Книжко", "Книга"),
            Elf("Медко", "Сладкиш"),
            HelperElf("Сръчко"),
        ]
        for gift in gifts:
            for elf in elves:
                if elf.can_make(gift):      # polymorphism: Elf or HelperElf
                    elf.assign(gift)
                    break
        return elves

    def load_sleigh(self, deliveries):
        """Put as many gifts as fit into the sleigh.

        Returns the sleigh and a list of {"child", "gift"} that did not fit
        (they wait for a second trip).
        """
        sleigh = Sleigh(Workshop.SLEIGH_MAX_KG)
        left_behind = []
        for entry in deliveries:
            for gift in entry["gifts"]:
                try:
                    sleigh.add(gift)
                except ValueError:
                    left_behind.append({"child": entry["child"], "gift": gift})
        return sleigh, left_behind

    def route(self):
        """Sleigh route: children grouped by city, cities in A-Z order.

        Returns a list of stops; each stop has the city, the deliveries
        (child + gifts) and how many gifts are left there.
        """
        stops = {}
        for child in self.__children:
            if child.city not in stops:
                stops[child.city] = {"city": child.city,
                                     "deliveries": [],
                                     "gift_count": 0}
            gifts = self.gifts_for(child)
            stops[child.city]["deliveries"].append(
                {"child": child, "gifts": gifts})
            stops[child.city]["gift_count"] += len(gifts)
        return [stops[city] for city in sorted(stops)]

    @staticmethod
    def advent_calendar(today=None):
        """The 25 doors of the advent calendar, in the order they hang.

        Every door has a state: "open" (the day has passed), "today" or
        "closed". Outside December all doors are closed; after Christmas
        all of them are open. A closed door also says in how many days
        it opens ("wait").
        """
        today = today or date.today()
        doors = []
        for day in Workshop.DOOR_ORDER:
            if today.month != 12 or day > today.day:
                state = "closed"
            elif day == today.day:
                state = "today"
            else:
                state = "open"
            door = {"day": day,
                    "state": state,
                    "surprise": Workshop.DOOR_SURPRISES[day - 1]}
            if state == "closed":
                door["wait"] = (date(today.year, 12, day) - today).days
            doors.append(door)
        return doors

    def workshop_news(self):
        """25 lines of news, one for every door of the advent calendar.

        The news follows the real data like a story of December: first
        the letters arrive, then the elves make the gifts and the naughty
        children get coal, and in the last days before Christmas the
        sleigh is loaded and the route is ready. Quiet days fill the gap
        when there is less news than days. Day 25 is always Christmas.
        """
        report = self.report()
        elves = report["elves"]

        story = []
        for child in self.__children:
            story.append(f"Пристигна писмото на {child.name} от {child.city}.")
        for entry in report["deliveries"]:
            child = entry["child"]
            if not child.is_nice:
                continue
            for gift in entry["gifts"]:
                # The same rule as assign_to_elves(): the first elf who
                # can make the gift (polymorphism: Elf or HelperElf).
                elf = next(elf for elf in elves if elf.can_make(gift))
                story.append(
                    f"{elf.name} прави подарък за {child.name}: {gift.name}.")
        for child in report["naughty"]:
            story.append(f"{child.name} ще получи въглен "
                         f"(поведение: {child.behavior}).")

        ending = []
        if report["gift_count"]:
            sleigh = report["sleigh"]
            ending.append(f"Шейната е натоварена: {sleigh.total_kg} "
                          f"от {sleigh.max_kg} кг.")
        left = len(report["left_behind"])
        if left == 1:
            ending.append("Не се побра 1 подарък. Ще има втори курс.")
        elif left:
            ending.append(f"Не се побраха {left} подаръка. "
                          f"Ще има втори курс.")
        cities = [stop["city"] for stop in self.route()]
        if cities:
            ending.append(f"Маршрутът е готов: {', '.join(cities)}.")

        # Days 1-24: the story, then quiet days, then the ending.
        room = 24 - len(ending)
        news = story[:room]
        for index in range(room - len(news)):
            news.append(Workshop.QUIET_DAYS[index % len(Workshop.QUIET_DAYS)])
        news.extend(ending)
        gifts = count_text(report["gift_count"], "подарък", "подаръка")
        children = count_text(report["children_count"], "дете", "деца")
        news.append(f"Весела Коледа! Шейната носи {gifts} на {children}.")
        return news

    def advent_diary(self, today=None):
        """The news of the days that are already open, newest first.

        Each entry is {"day", "note", "is_today"}. Outside December
        (before it) the diary is empty; after Christmas it is complete.
        """
        today = today or date.today()
        if today.month != 12:
            return []
        news = self.workshop_news()
        last_day = min(today.day, 25)
        return [{"day": day,
                 "note": news[day - 1],
                 "is_today": day == today.day}
                for day in range(last_day, 0, -1)]

    @staticmethod
    def days_until_christmas(today=None):
        """Days left until 25 December (0 on Christmas day itself)."""
        today = today or date.today()
        christmas = date(today.year, 12, 25)
        if today > christmas:
            christmas = date(today.year + 1, 12, 25)
        return (christmas - today).days

    # ----- private helpers ---------------------------------------------

    @staticmethod
    def __next_id(items):
        return max((item.id for item in items), default=0) + 1

    def __save(self):
        self.__storage.save(self.__children, self.__gifts)
