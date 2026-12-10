"""Controller for the gift catalog (/gifts ...)."""

from flask import Blueprint, render_template, request

from models import workshop

gifts_bp = Blueprint("gifts", __name__, url_prefix="/gifts")


@gifts_bp.route("")
def list_gifts():
    # Optional filter from the address, e.g. /gifts?category=Книга
    category = request.args.get("category", "")
    return render_template("gifts/list.html",
                           gifts=workshop.gifts_in_category(category),
                           categories=workshop.categories(),
                           selected=category)
