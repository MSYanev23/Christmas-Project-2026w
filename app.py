"""Entry point: creates the Flask application and connects all parts."""

from flask import Flask, render_template

from controllers.child_controller import children_bp
from controllers.gift_controller import gifts_bp
from controllers.main_controller import main_bp


def create_app():
    app = Flask(__name__)
    app.secret_key = "ho-ho-ho"     # needed for flash messages

    app.register_blueprint(main_bp)
    app.register_blueprint(gifts_bp)
    app.register_blueprint(children_bp)

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("404.html"), 404

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
