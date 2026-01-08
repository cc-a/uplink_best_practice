from flask import Flask, jsonify, request


def create_app(config=None):
    """Create and configure the Flask application."""
    app = Flask(__name__)
    if config:
        app.config.update(config)

    @app.route("/simple_ep")
    def simple_ep():
        return jsonify(key1=1, key2="value2")

    @app.route("/path_ep/<path_arg>/")
    def path_ep(path_arg: str):
        return jsonify(key1=2, key2=path_arg)

    @app.route("/query_ep/")
    def query_ep():
        return jsonify(key1=3, key2="whatever")

    @app.route("/error_ep/")
    def error_ep():
        return jsonify(error="something went wrong"), 500

    @app.route("/post_ep/", methods=["POST"])
    def post_ep():
        print("Received POST data:", request.json)
        return "", 201

    @app.route("/private_ep/<farenheit>/")
    def private_ep(farenheit: str):
        return jsonify(key1=3, key2="whatever")

    @app.errorhandler(404)
    def not_found(e):
        return jsonify(error="not found"), 404

    return app
