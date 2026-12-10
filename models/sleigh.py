"""Sleigh: carries the gifts, but only up to a maximum load.

OOP principles shown here:
- Encapsulation: the maximum load and the list of loaded gifts are
  private; gifts can only be added through add(), which checks the limit.
- Polymorphism: add() calls gift.weight() on any kind of gift - every
  class calculates its own weight.
"""

from models.gift import to_number


class Sleigh:
    def __init__(self, max_kg):
        max_kg = to_number(max_kg, "Максимален товар")
        if max_kg <= 0:
            raise ValueError(
                "Максималният товар трябва да е положително число.")
        self.__max_kg = max_kg
        self.__load = []

    @property
    def max_kg(self):
        return self.__max_kg

    @property
    def load(self):
        """A copy of the loaded gifts."""
        return list(self.__load)

    @property
    def total_kg(self):
        return round(sum(gift.weight() for gift in self.__load), 2)

    @property
    def free_kg(self):
        return round(self.__max_kg - self.total_kg, 2)

    def add(self, gift):
        """Load a gift; raises ValueError if it would be too heavy."""
        if round(self.total_kg + gift.weight(), 2) > self.__max_kg:
            raise ValueError(f"„{gift.name}“ не се побира в шейната.")
        self.__load.append(gift)
