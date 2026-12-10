"""Elves who make the gifts in the workshop.

OOP principles shown here:
- Encapsulation: the specialty and the list of tasks are private; tasks
  are only added through assign().
- Inheritance: HelperElf is an Elf and reuses all of its code.
- Polymorphism: HelperElf overrides can_make(), so the workshop can ask
  every elf the same question without checking which kind of elf it is.
"""


class Elf:
    """An elf who only makes one kind of gift (its specialty)."""

    def __init__(self, name, specialty):
        self.name = name
        self.__specialty = specialty
        self.__tasks = []

    @property
    def specialty(self):
        return self.__specialty

    @property
    def tasks(self):
        """A copy of the gifts this elf has to make."""
        return list(self.__tasks)

    @property
    def task_count(self):
        return len(self.__tasks)

    @property
    def hours(self):
        return round(sum(gift.production_time() for gift in self.__tasks), 1)

    def can_make(self, gift):
        return gift.category() == self.__specialty

    def assign(self, gift):
        self.__tasks.append(gift)


class HelperElf(Elf):
    """An elf without a specialty who makes everything else."""

    def __init__(self, name):
        super().__init__(name, "всичко останало")

    def can_make(self, gift):
        return True
