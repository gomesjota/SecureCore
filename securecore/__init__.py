from flask import Flask


def criar_app():
    app = Flask(__name__)

    @app.get("/")
    def inicio():
        return "SecureCore Enterprise"

    return app
