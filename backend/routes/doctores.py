import sqlite3
from flask import Blueprint, jsonify, request
from database import get_conn

bp = Blueprint("doctores", __name__, url_prefix="/api/doctores")

CAMPOS = ["nombre", "especialidad", "telefono", "email"]


def _validar(data):
    if not data or not str(data.get("nombre", "")).strip():
        return "El nombre es obligatorio."
    if not str(data.get("especialidad", "")).strip():
        return "La especialidad es obligatoria."
    return None


@bp.get("")
def listar():
    with get_conn() as conn:
        filas = conn.execute("SELECT * FROM doctores ORDER BY nombre").fetchall()
    return jsonify([dict(f) for f in filas])


@bp.post("")
def crear():
    data = request.get_json(silent=True)
    error = _validar(data)
    if error:
        return jsonify({"error": error}), 400
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO doctores (nombre, especialidad, telefono, email) VALUES (?, ?, ?, ?)",
            [data.get(c, "").strip() for c in CAMPOS],
        )
    return jsonify({"id": cur.lastrowid}), 201


@bp.put("/<int:did>")
def actualizar(did):
    data = request.get_json(silent=True)
    error = _validar(data)
    if error:
        return jsonify({"error": error}), 400
    with get_conn() as conn:
        cur = conn.execute(
            "UPDATE doctores SET nombre=?, especialidad=?, telefono=?, email=? WHERE id=?",
            [data.get(c, "").strip() for c in CAMPOS] + [did],
        )
    if cur.rowcount == 0:
        return jsonify({"error": "Doctor no encontrado."}), 404
    return jsonify({"ok": True})


@bp.delete("/<int:did>")
def eliminar(did):
    try:
        with get_conn() as conn:
            cur = conn.execute("DELETE FROM doctores WHERE id=?", [did])
        if cur.rowcount == 0:
            return jsonify({"error": "Doctor no encontrado."}), 404
        return jsonify({"ok": True})
    except sqlite3.IntegrityError:
        return jsonify({"error": "No se puede eliminar: el doctor tiene citas."}), 409
