"""JsonStorage: saves and loads the workshop data to/from a JSON file.

OOP principle shown here - Encapsulation (and abstraction): the file path
is private (__path) and the rest of the program only calls save() and
load(). If the JSON file is ever replaced by a database, only this file
has to change.
"""

import json
import os

from models.child import Child
from models.gift import GIFT_TYPES


class JsonStorage:
    def __init__(self, path):
        self.__path = path

    def save(self, children, gifts):
        """Write all children and gifts to the JSON file."""
        data = {
            "gifts": [gift.to_dict() for gift in gifts],
            "children": [child.to_dict() for child in children],
        }
        folder = os.path.dirname(self.__path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(self.__path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)

    def load(self):
        """Read the JSON file and return (children, gifts) as objects.

        If the file does not exist yet, two empty lists are returned.
        """
        if not os.path.exists(self.__path):
            return [], []

        try:
            with open(self.__path, encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError(
                f"The data file {self.__path} is not valid JSON: {error}")

        gifts = [self.__gift_from_dict(item) for item in data.get("gifts", [])]

        # Wishes are stored as gift ids - link them back to the gift objects.
        gifts_by_id = {gift.id: gift for gift in gifts}
        children = []
        for item in data.get("children", []):
            child = Child.from_dict(item)
            for gift_id in item.get("wishes", []):
                if gift_id in gifts_by_id:
                    child.add_wish(gifts_by_id[gift_id])
            children.append(child)

        return children, gifts

    @staticmethod
    def __gift_from_dict(item):
        """Pick the right class by category and let it build itself."""
        category = item.get("category")
        gift_class = GIFT_TYPES.get(category)
        if gift_class is None:
            raise ValueError(
                f"Unknown gift category in data file: {category!r}")
        return gift_class.from_dict(item)
