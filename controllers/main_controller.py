"""Controller for the home page, the report, the route and the theme.

Controllers contain no business logic: they only call the model and
choose which template to show.
"""

from flask import (Blueprint, redirect, render_template, request, session,
                   url_for)

from models import workshop

main_bp = Blueprint("main", __name__)

# Light / dark mode is only about how the site looks, so it is handled
# here and not in the model. Each click moves to the next theme.
NEXT_THEME = {"auto": "dark", "dark": "light", "light": "auto"}


@main_bp.route("/")
def index():
    return render_template("index.html",
                           days_left=workshop.days_until_christmas(),
                           doors=workshop.advent_calendar(),
                           diary=workshop.advent_diary(),
                           report=workshop.report())


@main_bp.route("/report")
def report():
    # All calculations happen in the model - the template only shows them.
    return render_template("report.html", report=workshop.report())


@main_bp.route("/route")
def route():
    return render_template("route.html", stops=workshop.route())


@main_bp.route("/theme", methods=["POST"])
def switch_theme():
    """Switch auto -> dark -> light -> auto and go back to the same page."""
    current = session.get("theme", "auto")
    session["theme"] = NEXT_THEME.get(current, "auto")
    # Only go back to a page of this site (never to another website).
    next_page = request.form.get("next", "")
    if not next_page.startswith("/") or next_page.startswith("//"):
        next_page = url_for("main.index")
    return redirect(next_page)
