"""Model layer: data and business logic. Must never import Flask.

This file creates the single Workshop object that the whole application
shares. Controllers use it with:  from models import workshop
"""

import os

from models.storage import JsonStorage
from models.workshop import Workshop

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(PROJECT_DIR, "data", "workshop.json")

workshop = Workshop(JsonStorage(DATA_FILE))
