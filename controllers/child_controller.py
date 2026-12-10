"""Controller for the children pages (/children ...)."""

from flask import Blueprint, abort, render_template

from models import workshop

children_bp = Blueprint("children", __name__, url_prefix="/children")


@children_bp.route("")
def list_children():
    return render_template("children/list.html", children=workshop.children)


@children_bp.route("/<int:child_id>")
def detail(child_id):
    child = workshop.find_child(child_id)
    if child is None:
        abort(404)
    return render_template("children/detail.html", child=child)
