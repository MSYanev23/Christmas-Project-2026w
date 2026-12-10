"""Controller for the gift catalog (/gifts ...)."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from models import workshop

gifts_bp = Blueprint("gifts", __name__, url_prefix="/gifts")


@gifts_bp.route("")
def list_gifts():
    # Optional filter and sorting from the address,
    # e.g. /gifts?category=Книга&sort=price
    category = request.args.get("category", "")
    sort = request.args.get("sort", "")
    gifts = workshop.gifts_in_category(category, sort == "price")
    return render_template("gifts/list.html",
                           gifts=gifts,
                           categories=workshop.categories(),
                           selected=category,
                           sort=sort)


@gifts_bp.route("/new", methods=["GET", "POST"])
def new_gift():
    # The kind of gift comes from the address (GET) or the form (POST).
    category = request.values.get("category", "")
    if request.method == "POST":
        try:
            gift = workshop.add_gift(category, request.form)
            flash(f"Подаръкът „{gift.name}“ е добавен!", "success")
            return redirect(url_for("gifts.list_gifts"))
        except ValueError as error:
            flash(str(error), "error")      # the message comes from the model
    return render_template("gifts/new.html",
                           categories=workshop.categories(),
                           selected=category,
                           fields=workshop.extra_fields(category),
                           form=request.form)
