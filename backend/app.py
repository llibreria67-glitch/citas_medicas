"""Backend de la app de citas médicas (Flask + SQLite).

Ejecutar:  python app.py   ->  http://127.0.0.1:5000
"""
from flask import Flask, jsonify

from database import init_db
from routes import citas, doctores, pacientes


def create_app():
    app = Flask(__name__)
    init_db()
    app.register_blueprint(pacientes.bp)
    app.register_blueprint(doctores.bp)
    app.register_blueprint(citas.bp)

    @app.get("/api/salud")
    def salud():
        return jsonify({"estado": "ok"})

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=True)
