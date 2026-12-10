"""Controller for the home page, the workshop report and the sleigh route.

Controllers contain no business logic: they only call the model and
choose which template to show.
"""

from flask import Blueprint, render_template

from models import workshop

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return render_template("index.html",
                           days_left=workshop.days_until_christmas(),
                           doors=workshop.advent_calendar(),
                           report=workshop.report())


@main_bp.route("/report")
def report():
    # All calculations happen in the model - the template only shows them.
    return render_template("report.html", report=workshop.report())


@main_bp.route("/route")
def route():
    return render_template("route.html", stops=workshop.route())
