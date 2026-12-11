import sqlite3
from flask import Blueprint, jsonify, request
from database import get_conn

bp = Blueprint("pacientes", __name__, url_prefix="/api/pacientes")

CAMPOS = ["nombre", "cedula", "telefono", "email", "fecha_nacimiento"]


def _validar(data):
    if not data or not str(data.get("nombre", "")).strip():
        return "El nombre es obligatorio."
    if not str(data.get("cedula", "")).strip():
        return "La cédula es obligatoria."
    return None


@bp.get("")
def listar():
    with get_conn() as conn:
        filas = conn.execute("SELECT * FROM pacientes ORDER BY nombre").fetchall()
    return jsonify([dict(f) for f in filas])


@bp.post("")
def crear():
    data = request.get_json(silent=True)
    error = _validar(data)
    if error:
        return jsonify({"error": error}), 400
    try:
        with get_conn() as conn:
            cur = conn.execute(
                "INSERT INTO pacientes (nombre, cedula, telefono, email, fecha_nacimiento) "
                "VALUES (?, ?, ?, ?, ?)",
                [data.get(c, "").strip() for c in CAMPOS],
            )
        return jsonify({"id": cur.lastrowid}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "Ya existe un paciente con esa cédula."}), 409


@bp.put("/<int:pid>")
def actualizar(pid):
    data = request.get_json(silent=True)
    error = _validar(data)
    if error:
        return jsonify({"error": error}), 400
    try:
        with get_conn() as conn:
            cur = conn.execute(
                "UPDATE pacientes SET nombre=?, cedula=?, telefono=?, email=?, "
                "fecha_nacimiento=? WHERE id=?",
                [data.get(c, "").strip() for c in CAMPOS] + [pid],
            )
        if cur.rowcount == 0:
            return jsonify({"error": "Paciente no encontrado."}), 404
        return jsonify({"ok": True})
    except sqlite3.IntegrityError:
        return jsonify({"error": "Ya existe un paciente con esa cédula."}), 409


@bp.delete("/<int:pid>")
def eliminar(pid):
    try:
        with get_conn() as conn:
            cur = conn.execute("DELETE FROM pacientes WHERE id=?", [pid])
        if cur.rowcount == 0:
            return jsonify({"error": "Paciente no encontrado."}), 404
        return jsonify({"ok": True})
    except sqlite3.IntegrityError:
        return jsonify({"error": "No se puede eliminar: el paciente tiene citas."}), 409
