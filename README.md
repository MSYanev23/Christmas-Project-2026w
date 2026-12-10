# 🎄 Santa's Workshop

A Flask web application that helps Santa's elves prepare for Christmas:
they keep a list of the children who wrote letters, track who was nice or
naughty, manage a catalog of gifts and get a report of how much work is
waiting in the workshop.

The website itself is in Bulgarian; the code, comments and this file are
in English.

**Author:** Martin Yanev

---

## How to run

You need **Python 3.10+** and **Flask 3**. Nothing else: no database and no
internet connection.

If Flask is already installed (as on the school computers):

```bash
python app.py
```

Otherwise, create a virtual environment first:

```bash
python -m venv venv
venv\Scripts\activate            # Windows
source venv/bin/activate         # Linux / macOS
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in the browser. Stop the server with
`Ctrl+C`.

### Tests

```bash
python test_models.py      # console check of the models, prints [OK] / [FAIL]
python -m unittest         # 50 automated tests (tests/ folder)
```

### Data

Everything is saved to `data/workshop.json` after every change and loaded
again on start, so nothing is lost when the server restarts. The file
comes with demo data: 6 children and 11 gifts. To bring the demo data
back after trying things out:

```bash
git checkout data/workshop.json
```

---

## Pages

| Method    | Address                  | What it does                                        |
|-----------|--------------------------|-----------------------------------------------------|
| GET       | `/`                      | Advent calendar, countdown and workshop diary       |
| GET       | `/gifts`                 | Gift catalog (`?category=Книга`, `?sort=price`)     |
| GET, POST | `/gifts/new`             | Form for a new gift                                 |
| GET       | `/children`              | List of children                                    |
| GET, POST | `/children/new`          | Form for a new child                                |
| GET       | `/children/<id>`         | Details of a child                                  |
| POST      | `/children/<id>/deed`    | Good or bad deed (`type` = `good` / `bad`)          |
| GET, POST | `/children/<id>/letter`  | Letter to Santa: choose up to 3 gifts               |
| GET       | `/report`                | Workshop report, elves and sleigh                   |
| GET       | `/route`                 | Sleigh route: children grouped by city              |
| POST      | `/theme`                 | Switch the theme: automatic → dark → light          |

---

## Project structure (MVC)

```
├── app.py                  # creates the Flask app and registers the Blueprints
├── models/                 # MODEL - data and business logic, no Flask, no HTML
│   ├── __init__.py         # creates the single shared `workshop` object
│   ├── gift.py             # Gift (abstract) + Toy, Book, Sweet, Puzzle, Coal
│   ├── child.py            # Child
│   ├── workshop.py         # Workshop - all the logic of the workshop
│   ├── storage.py          # JsonStorage - saving / loading the JSON file
│   ├── sleigh.py           # Sleigh (bonus)
│   └── elf.py              # Elf, HelperElf (bonus)
├── controllers/            # CONTROLLER - Flask Blueprints, no business logic
│   ├── main_controller.py  # /, /report, /route, /theme
│   ├── gift_controller.py  # /gifts ...
│   └── child_controller.py # /children ...
├── templates/              # VIEW - Jinja2 templates, no calculations
│   └── _icons.html         # icon() and gift_icon() macros
├── static/
│   ├── style.css           # the whole Christmas design
│   ├── icons.svg           # all icons, drawn for this project
│   └── fonts/              # Yeseva One and Bad Script (+ their licenses)
├── data/workshop.json      # the saved data
├── test_models.py          # console check of the models
└── tests/                  # unittest tests (bonus)
```

The three rules of MVC are kept everywhere:

- **Models** never import Flask and never produce HTML.
- **Controllers** only read the request, call one model method and choose
  a template. For example, `new_child()` does not check the age: it calls
  `workshop.add_child()`, catches the `ValueError` the model raises and
  shows its message with `flash()`.
- **Templates** only show ready data. Totals, counts, sorting and
  grouping are all done in `Workshop`.

The light / dark theme is the one thing that is not in the model: it is
only about how the site looks, not about the workshop, so
`main_controller.switch_theme()` keeps the choice in Flask's `session`.

---

## Where the four OOP principles are

### Abstraction

- `models/gift.py`, class **`Gift`**: an abstract class (`ABC`) with three
  abstract methods: `category()`, `production_time()` and `weight()`.
  `Gift(1, "Нещо", 5)` raises `TypeError`, because a "general gift" does
  not exist, only concrete toys, books, etc.
- `models/workshop.py`, class **`Workshop`**: hides the complexity. A
  controller only calls `workshop.report()` and does not know how the
  report, the sleigh load or the elves' work are calculated.
- `models/storage.py`, class **`JsonStorage`**: hides how the data is
  stored. Replacing JSON with a database would only change this file.

### Encapsulation

- `Gift`: private `__name` and `__price` with `@property` and setters that
  raise `ValueError` (empty name, negative price). The subclasses have
  validated `min_age`, `pages`, `weight_g` and `pieces`.
- `Child` (`models/child.py`):
  - `__behavior` is read-only (no setter) and only changes through
    `add_good_deed()` / `add_bad_deed()`.
  - `__wishes` only changes through `add_wish()`, which checks the limit of
    3 wishes and the age limit. The `wishes` property returns a copy.
  - `age` and `name` have validating setters.
- `Workshop`: private `__children`, `__gifts`, `__storage`. The public
  properties return copies.
- `JsonStorage`: private `__path`. `Sleigh`: private `__max_kg` and `__load`.
  `Elf`: private `__specialty` and `__tasks`.

### Inheritance

- `Toy`, `Book`, `Sweet`, `Puzzle` and `Coal` inherit `Gift`
  (`models/gift.py`). They call `super().__init__()` and extend
  `super().to_dict()` with their own fields.
- `HelperElf` inherits `Elf` (`models/elf.py`) and calls `super().__init__()`.

### Polymorphism

- Every gift class has its own `category()`, `production_time()` and
  `weight()`. The code that uses them never checks the type of the gift
  (there is no `if type(gift) == Toy` anywhere):
  - `Workshop.report()` sums `production_time()` and counts `category()`
    for all gifts.
  - `Sleigh.add()` calls `gift.weight()`.
  - The templates call `gift.describe()`.
- `Gift.details()` returns an empty text; every kind overrides it with its
  own fact ("от 3 години", "320 страници", "150 грама", "500 части"). The
  catalog shows `gift.details()` for any gift.
- `Gift.is_suitable_for(age)` returns `True`; `Toy` overrides it with an
  age check. `Child.add_wish()` and the letter page simply call it on any
  gift.
- `HelperElf.can_make()` overrides `Elf.can_make()`. The workshop asks
  every elf the same question in `assign_to_elves()` and when it writes
  the news of the advent calendar (`workshop_news()`).
- `from_dict()`: `JsonStorage` and `Workshop.add_gift()` pick the class from
  `GIFT_TYPES` and let it build itself.
- Special methods: `__str__` (`Gift`, `Child`) and `__lt__` (`Gift`,
  comparing by price, which is what lets `sorted(gifts)` work).

**Adding a new kind of gift** only needs a new class and one line in
`GIFT_TYPES`. `Puzzle` was added exactly like this, and the catalog, the
form, the report, the sleigh and the elves work with it without any
other change.

---

## Bonus tasks

| Bonus | Where |
|-------|-------|
| Sleigh with a maximum load; `weight()` for every gift | `models/sleigh.py`, `Gift.weight()`, `Workshop.load_sleigh()`, report page |
| Elves with a specialty share out the work | `models/elf.py`, `Workshop.assign_to_elves()`, report page |
| Sleigh route grouped by city | `Workshop.route()`, `/route` |
| Sorting with `__lt__` | `Gift.__lt__`, `/gifts?sort=price` |
| Automated tests with `unittest` | `tests/` (50 tests) |
| New kind of gift without changing `Workshop` | `Puzzle` in `models/gift.py` |

---

## Design

The site looks like a Christmas **advent calendar**: pine green, berry red,
gold and snow white. It is plain HTML and CSS: **no JavaScript**, no CSS
framework and nothing loaded from the internet.

- **Home:** an advent calendar with 25 doors in mixed order. Past doors
  stand open, today's door opens on click, and a closed door rattles and
  says how many days are left. Under the calendar, the **workshop diary**
  shows one piece of news for every opened day, written from the real data
  (`Workshop.workshop_news()`): letters arrive, elves make the gifts, the
  sleigh is loaded. Today's news appears when today's door is opened.
- **Gift catalog:** wrapped presents on wooden shelves. The wrapping paper
  shows the kind of gift and the height of the box shows its hours of
  work.
- **Children:** Santa's list on a paper scroll with "nice" / "naughty"
  stamps; a child's page has a behaviour scale and gift tags; the letter
  is written in a lined school notebook.
- **Forms:** order slips for the workshop; the kind of gift is chosen on
  tiles with its wrapping paper.
- **Report:** a ledger, one small wrapped box for every gift and every
  elf's task, and a load bar for the sleigh.
- **Dark mode:** follows the computer's setting, or the theme button in
  the header (automatic → dark → light). Every colour in `style.css` has a
  light and a dark value (`light-dark()`).
- **Icons:** drawn for this project in `static/icons.svg` and used with the
  `icon("name")` macro.
- **Fonts:** Yeseva One (titles) and Bad Script (handwriting) are stored in
  `static/fonts`, so the site works offline. Both use the SIL Open Font
  License; the license files are next to the fonts.
- Animations (falling snow, doors, stamps) are turned off when the
  computer asks for reduced motion.
