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

    # ----- common behaviour, shared by all subclasses ------------------

    def is_suitable_for(self, age):
        """Can a child of this age receive the gift? Most gifts: yes.

        Subclasses with an age limit (Toy) override this method, so the
        rest of the code never has to check what kind of gift it holds.
        """
        return True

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
        """Compare gifts by price, so sorted(gifts) orders them cheapest first."""
        return self.price < other.price
