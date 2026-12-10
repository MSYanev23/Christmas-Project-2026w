"""Console check of the model classes - no Flask needed (stage 1 of the spec).

Run from the project folder:
    python test_models.py

Every check prints what it does and its result. The automated unittest
tests live in the tests/ folder.
"""

from models.child import Child
from models.gift import Book, Coal, Gift, Sweet, Toy


def section(title):
    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


def expect_error(error_type, action, description):
    """Run action() and print whether it raised the expected error."""
    try:
        action()
    except error_type as error:
        print(f"[OK] {description} -> {error_type.__name__}: {error}")
    else:
        print(f"[FAIL] {description} -> no {error_type.__name__} was raised!")


def main():
    section("1. Abstraction: Gift cannot be instantiated")
    expect_error(TypeError, lambda: Gift(1, "Нещо", 5), "Gift(1, 'Нещо', 5)")

    section("2. Inheritance + polymorphism: same call, different answers")
    gifts = [
        Toy(1, "Дървено влакче", 35, 3),
        Book(2, "Приказки на Андерсен", 18.5, 320),
        Sweet(3, "Шоколадов Дядо Коледа", 6, 150),
        Coal(),
    ]
    for gift in gifts:
        # print(gift) calls __str__ -> describe(), which uses
        # category() and production_time() of the concrete class
        print(f"{type(gift).__name__:6} | {gift} | {gift.to_dict()}")

    print("\nSorted by price (__lt__):")
    for gift in sorted(gifts):
        print(f"  {gift.price:>6} - {gift.name}")

    section("3. Encapsulation: validated setters")
    expect_error(ValueError, lambda: Toy(9, "Топка", -5, 3), "Negative price")
    expect_error(ValueError, lambda: Book(9, "   ", 10, 100),
                 "Empty gift name")
    expect_error(ValueError, lambda: Book(9, "Книга", 10, 0),
                 "Book with 0 pages")
    expect_error(ValueError, lambda: Child(9, "", 5, "София"),
                 "Empty child name")
    expect_error(ValueError, lambda: Child(9, "Иван", 0, "София"), "Age 0")
    expect_error(ValueError, lambda: Child(9, "Иван", 15, "София"), "Age 15")
    expect_error(ValueError, lambda: Child(9, "Иван", "abc", "София"),
                 "Age 'abc'")

    section("4. Encapsulation: behaviour points")
    child = Child(1, "Мария", 6, "Пловдив")
    print(f"Start: {child.behavior} points, nice = {child.is_nice}")
    child.add_bad_deed()
    child.add_bad_deed()
    print(f"After 2 bad deeds: {child.behavior} points, "
          f"nice = {child.is_nice}")
    child.add_good_deed()
    child.add_good_deed()
    child.add_good_deed()
    print(f"After 3 good deeds: {child.behavior} points, "
          f"nice = {child.is_nice}")

    def set_behavior():
        child.behavior = 100

    expect_error(AttributeError, set_behavior,
                 "child.behavior = 100 (no setter)")

    section("5. Wishes: max 3, age limit, no duplicates")
    big_toy = Toy(10, "Дрон с камера", 120, 12)
    expect_error(ValueError, lambda: child.add_wish(big_toy),
                 "Toy for 12+ to a 6-year-old")

    child.add_wish(gifts[0])
    child.add_wish(gifts[1])
    expect_error(ValueError, lambda: child.add_wish(gifts[1]),
                 "Same gift twice")
    child.add_wish(gifts[2])
    print("Wishes:", [gift.name for gift in child.wishes])
    candy = Sweet(11, "Бонбони", 2, 50)
    expect_error(ValueError, lambda: child.add_wish(candy), "4th wish")

    copy = child.wishes
    copy.clear()
    print(f"Clearing the returned copy leaves {len(child.wishes)} real wishes")
    print("child.to_dict():", child.to_dict())

    print("\nDone.")


if __name__ == "__main__":
    main()
