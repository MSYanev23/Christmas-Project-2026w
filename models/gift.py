"""Gift hierarchy: the abstract Gift class and its concrete kinds.

OOP principles shown here:
- Abstraction: Gift is an abstract base class (ABC). It defines WHAT every
  gift can do (category, production_time) without saying HOW.
- Encapsulation: the price is stored in the private attribute __price and
  can only be changed through a validating setter.
"""

from abc import ABC, abstractmethod


def to_number(value, field_label):
    """Convert form/JSON input to a number, with a friendly error message.

    Raises ValueError (with a Bulgarian message, because it is shown on
    the website) when the value is not a valid number.
    """
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"Полето „{field_label}“ трябва да е число.")
    # Keep whole numbers as int, so 3.0 is shown as 3.
    return int(number) if number.is_integer() else number


class Gift(ABC):
    """Common template for every gift. Cannot be instantiated directly."""

    def __init__(self, gift_id, name, price):
        self.id = gift_id
        self.name = name      # goes through the name setter
        self.price = price    # goes through the price setter

    # ----- encapsulated attributes -----------------------------------

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        value = str(value).strip()
        if not value:
            raise ValueError("Името на подаръка не може да е празно.")
        self.__name = value

    @property
    def price(self):
        return self.__price

    @price.setter
    def price(self, value):
        value = to_number(value, "Цена")
        if value < 0:
            raise ValueError("Цената не може да е отрицателна.")
        self.__price = value

    # ----- abstract methods: every subclass MUST implement them --------

    @abstractmethod
    def category(self):
        """Return the kind of gift as text (shown on the website)."""

    @abstractmethod
    def production_time(self):
        """Return how many hours the elves need to make this gift."""

    @abstractmethod
    def weight(self):
        """Return the weight in kilograms (used when loading the sleigh)."""

    # ----- common behaviour, shared by all subclasses ------------------

    def is_suitable_for(self, age):
        """Can a child of this age receive the gift? Most gifts: yes.

        Subclasses with an age limit (Toy) override this method, so the
        rest of the code never has to check what kind of gift it holds.
        """
        return True

    def details(self):
        """One short fact about this kind of gift, shown in the catalog.

        The base class has nothing to add; every kind of gift overrides
        this method with its own fact (age, pages, grams, pieces).
        """
        return ""

    def describe(self):
        """One-line description, e.g. 'Влакче (Играчка) – 3 ч.'."""
        return f"{self.name} ({self.category()}) – {self.production_time()} ч."

    def to_dict(self):
        """Fields common to all gifts; subclasses extend this via super()."""
        return {
            "id": self.id,
            "category": self.category(),
            "name": self.name,
            "price": self.price,
        }

    # ----- special (dunder) methods ------------------------------------

    def __str__(self):
        return self.describe()

    def __lt__(self, other):
        """Compare by price, so sorted(gifts) puts the cheapest first."""
        return self.price < other.price


# =====================================================================
# Concrete gifts.
#
# OOP principles shown here:
# - Inheritance: every class below inherits Gift and reuses its code via
#   super().__init__() and super().to_dict().
# - Polymorphism: each class gives its own answer to category(),
#   production_time() and details(), so code can call them on any gift
#   without checking its type.
#
# from_dict() is a classmethod that builds a gift from a dictionary. It
# is used both when loading JSON and when reading the "new gift" form,
# so every class knows how to read its own specific fields.
#
# EXTRA_FIELDS lists the fields specific to each class as
# (field name, label, step) - the "new gift" form shows them.
# =====================================================================


class Toy(Gift):
    """A toy. Some toys are only for children above a minimum age."""

    EXTRA_FIELDS = [("min_age", "Минимална възраст (години)", "1")]

    def __init__(self, gift_id, name, price, min_age):
        super().__init__(gift_id, name, price)
        self.min_age = min_age

    @property
    def min_age(self):
        return self.__min_age

    @min_age.setter
    def min_age(self, value):
        value = to_number(value, "Минимална възраст")
        if not isinstance(value, int) or value < 0:
            raise ValueError("Минималната възраст трябва да е цяло число ≥ 0.")
        self.__min_age = value

    def category(self):
        return "Играчка"

    def production_time(self):
        return 3

    def weight(self):
        return 1

    def is_suitable_for(self, age):
        """Overrides Gift: a toy is only for children old enough."""
        return age >= self.min_age

    def details(self):
        # The youngest child is 1 year old, so "1+" means every child.
        if self.min_age <= 1:
            return "за всяка възраст"
        return f"от {self.min_age} години"

    def to_dict(self):
        data = super().to_dict()          # common fields from Gift
        data["min_age"] = self.min_age    # + the Toy-specific field
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(data["id"], data["name"], data["price"], data["min_age"])


class Book(Gift):
    """A book. Thicker books take longer to make."""

    EXTRA_FIELDS = [("pages", "Брой страници", "1")]

    def __init__(self, gift_id, name, price, pages):
        super().__init__(gift_id, name, price)
        self.pages = pages

    @property
    def pages(self):
        return self.__pages

    @pages.setter
    def pages(self, value):
        value = to_number(value, "Брой страници")
        if not isinstance(value, int) or value <= 0:
            raise ValueError(
                "Броят страници трябва да е цяло положително число.")
        self.__pages = value

    def category(self):
        return "Книга"

    def production_time(self):
        return 1 + self.pages // 100

    def weight(self):
        return self.pages / 500           # about 1 kg per 500 pages

    def details(self):
        return f"{self.pages} страници"

    def to_dict(self):
        data = super().to_dict()
        data["pages"] = self.pages
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(data["id"], data["name"], data["price"], data["pages"])


class Sweet(Gift):
    """A sweet treat, described by its weight in grams."""

    EXTRA_FIELDS = [("weight_g", "Тегло (г)", "any")]

    def __init__(self, gift_id, name, price, weight_g):
        super().__init__(gift_id, name, price)
        self.weight_g = weight_g

    @property
    def weight_g(self):
        return self.__weight_g

    @weight_g.setter
    def weight_g(self, value):
        value = to_number(value, "Тегло (г)")
        if value <= 0:
            raise ValueError("Теглото трябва да е положително число.")
        self.__weight_g = value

    def category(self):
        return "Сладкиш"

    def production_time(self):
        return 0.5

    def weight(self):
        return self.weight_g / 1000       # grams -> kilograms

    def details(self):
        return f"{self.weight_g} грама"

    def to_dict(self):
        data = super().to_dict()
        data["weight_g"] = self.weight_g
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(data["id"], data["name"], data["price"], data["weight_g"])


class Puzzle(Gift):
    """A jigsaw puzzle. Added later to show the power of polymorphism:
    the workshop, the report, the sleigh and the elves work with it
    without a single change - only this class and one line in GIFT_TYPES.
    """

    EXTRA_FIELDS = [("pieces", "Брой части", "1")]

    def __init__(self, gift_id, name, price, pieces):
        super().__init__(gift_id, name, price)
        self.pieces = pieces

    @property
    def pieces(self):
        return self.__pieces

    @pieces.setter
    def pieces(self, value):
        value = to_number(value, "Брой части")
        if not isinstance(value, int) or value <= 0:
            raise ValueError("Броят части трябва да е цяло положително число.")
        self.__pieces = value

    def category(self):
        return "Пъзел"

    def production_time(self):
        return 1 + self.pieces // 500

    def weight(self):
        return self.pieces / 1000         # about 1 kg per 1000 pieces

    def details(self):
        return f"{self.pieces} части"

    def to_dict(self):
        data = super().to_dict()
        data["pieces"] = self.pieces
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(data["id"], data["name"], data["price"], data["pieces"])


class Coal(Gift):
    """What naughty children get. Free, and never part of the catalog."""

    def __init__(self):
        super().__init__(0, "Въглен", 0)

    def category(self):
        return "Въглен"

    def production_time(self):
        return 0.1

    def weight(self):
        return 0.5


# Registry: category name -> class. Used to rebuild gifts from JSON and
# to create the right kind of gift from the "new gift" form.
# A new kind of gift only needs its class and one line here.
GIFT_TYPES = {
    "Играчка": Toy,
    "Книга": Book,
    "Сладкиш": Sweet,
    "Пъзел": Puzzle,
}
