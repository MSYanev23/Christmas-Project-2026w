"""The Child class: a child who has written to Santa.

OOP principle shown here - Encapsulation:
- __behavior (behaviour points) can only change through add_good_deed()
  and add_bad_deed(); there is no setter.
- __wishes can only change through add_wish() (which enforces the rules)
  and clear_wishes(); the wishes property returns a copy.
- name and age have setters that validate the value and raise ValueError.
"""

from models.gift import to_number


class Child:
    MAX_WISHES = 3
    MIN_AGE = 1
    MAX_AGE = 14

    def __init__(self, child_id, name, age, city, behavior=0):
        self.id = child_id
        self.name = name                    # validated by the setter
        self.age = age                      # validated by the setter
        self.city = str(city).strip()
        self.__behavior = int(behavior)     # private attribute
        self.__wishes = []                  # private attribute

    # ----- validated attributes ----------------------------------------

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        value = str(value).strip()
        if not value:
            raise ValueError("Името на детето не може да е празно.")
        self.__name = value

    @property
    def age(self):
        return self._age

    @age.setter
    def age(self, value):
        value = to_number(value, "Възраст")
        is_whole = isinstance(value, int)
        if not is_whole or not Child.MIN_AGE <= value <= Child.MAX_AGE:
            raise ValueError(
                f"Възрастта трябва да е цяло число между "
                f"{Child.MIN_AGE} и {Child.MAX_AGE} години."
            )
        self._age = value

    # ----- behaviour ---------------------------------------------------

    @property
    def behavior(self):
        """Read-only: there is deliberately no setter."""
        return self.__behavior

    @property
    def is_nice(self):
        return self.__behavior >= 0

    def add_good_deed(self):
        self.__behavior += 1

    def add_bad_deed(self):
        self.__behavior -= 1

    # ----- wishes ------------------------------------------------------

    @property
    def wishes(self):
        """Return a copy, so outside code cannot modify the real list."""
        return list(self.__wishes)

    def add_wish(self, gift):
        """Add a gift to the letter, enforcing all the rules."""
        if len(self.__wishes) >= Child.MAX_WISHES:
            raise ValueError(f"Не може повече от {Child.MAX_WISHES} желания!")
        if gift in self.__wishes:
            raise ValueError(f"„{gift.name}“ вече е в писмото.")
        # Polymorphism: every gift answers is_suitable_for() in its own way.
        if not gift.is_suitable_for(self.age):
            raise ValueError(f"„{gift.name}“ е за по-големи деца.")
        self.__wishes.append(gift)

    def clear_wishes(self):
        """Empty the letter (used when the child writes a new one)."""
        self.__wishes.clear()

    # ----- saving / loading --------------------------------------------

    def to_dict(self):
        """Save the wishes only as gift ids (storage links them on load)."""
        return {
            "id": self.id,
            "name": self.name,
            "age": self.age,
            "city": self.city,
            "behavior": self.behavior,
            "wishes": [gift.id for gift in self.__wishes],
        }

    @classmethod
    def from_dict(cls, data):
        """Create a child from saved data (wishes are added by storage)."""
        return cls(data["id"], data["name"], data["age"], data["city"],
                   data.get("behavior", 0))

    def __str__(self):
        return f"{self.name}, {self.age} г., {self.city}"
