"""Controller for the children pages (/children ...)."""

from flask import (Blueprint, abort, flash, redirect, render_template,
                   request, url_for)

from models import workshop

children_bp = Blueprint("children", __name__, url_prefix="/children")


@children_bp.route("")
def list_children():
    return render_template("children/list.html", children=workshop.children)


@children_bp.route("/new", methods=["GET", "POST"])
def new_child():
    if request.method == "POST":
        try:
            # No checks here: the model validates the name and the age.
            child = workshop.add_child(request.form.get("name", ""),
                                       request.form.get("age", ""),
                                       request.form.get("city", ""))
            flash(f"Детето {child.name} е добавено!", "success")
            return redirect(url_for("children.list_children"))
        except ValueError as error:
            flash(str(error), "error")      # the message comes from the model
    return render_template("children/new.html", form=request.form)


@children_bp.route("/<int:child_id>")
def detail(child_id):
    child = workshop.find_child(child_id)
    if child is None:
        abort(404)
    return render_template("children/detail.html", child=child)


@children_bp.route("/<int:child_id>/deed", methods=["POST"])
def deed(child_id):
    child = workshop.find_child(child_id)
    if child is None:
        abort(404)
    try:
        workshop.record_deed(child, request.form.get("type", ""))
        flash(f"Делото е записано. {child.name} има {child.behavior} точки.",
              "success")
    except ValueError as error:
        flash(str(error), "error")
    return redirect(url_for("children.detail", child_id=child.id))


@children_bp.route("/<int:child_id>/letter", methods=["GET", "POST"])
def letter(child_id):
    child = workshop.find_child(child_id)
    if child is None:
        abort(404)
    if request.method == "POST":
        try:
            # The model checks the rules (max 3 wishes, age limits).
            workshop.write_letter(child, request.form.getlist("gift_ids"))
            flash("Писмото е изпратено до Дядо Коледа! ✉️", "success")
            return redirect(url_for("children.detail", child_id=child.id))
        except ValueError as error:
            flash(str(error), "error")
            return redirect(url_for("children.letter", child_id=child.id))
    return render_template("children/letter.html", child=child,
                           gifts=workshop.gifts)
