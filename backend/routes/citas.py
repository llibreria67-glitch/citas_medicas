from datetime import datetime
from flask import Blueprint, jsonify, request
from database import get_conn

bp = Blueprint("citas", __name__, url_prefix="/api/citas")

ESTADOS = ["Programada", "Completada", "Cancelada"]

SELECT_CITAS = """
    SELECT c.id, c.paciente_id, c.doctor_id, c.fecha, c.hora, c.motivo, c.estado,
           p.nombre AS paciente_nombre, d.nombre AS doctor_nombre,
           d.especialidad AS especialidad
    FROM citas c
    JOIN pacientes p ON p.id = c.paciente_id
    JOIN doctores d ON d.id = c.doctor_id
"""


def _validar(data, cita_id=None):
    """Devuelve (mensaje_error, codigo_http) o (None, None) si todo está bien."""
    if not data:
        return "Datos inválidos.", 400
    try:
        paciente_id = int(data.get("paciente_id"))
        doctor_id = int(data.get("doctor_id"))
    except (TypeError, ValueError):
        return "Debe seleccionar paciente y doctor.", 400
    try:
        datetime.strptime(data.get("fecha", ""), "%Y-%m-%d")
    except ValueError:
        return "Fecha inválida. Use el formato AAAA-MM-DD.", 400
    try:
        datetime.strptime(data.get("hora", ""), "%H:%M")
    except ValueError:
        return "Hora inválida. Use el formato HH:MM (24 horas).", 400
    if data.get("estado", "Programada") not in ESTADOS:
        return "Estado inválido.", 400

    with get_conn() as conn:
        if not conn.execute("SELECT 1 FROM pacientes WHERE id=?", [paciente_id]).fetchone():
            return "El paciente no existe.", 404
        if not conn.execute("SELECT 1 FROM doctores WHERE id=?", [doctor_id]).fetchone():
            return "El doctor no existe.", 404
        # Un doctor no puede tener dos citas activas a la misma fecha y hora
        if data.get("estado", "Programada") != "Cancelada":
            choque = conn.execute(
                "SELECT id FROM citas WHERE doctor_id=? AND fecha=? AND hora=? "
                "AND estado != 'Cancelada' AND id != ?",
                [doctor_id, data["fecha"], data["hora"], cita_id or -1],
            ).fetchone()
            if choque:
                return "El doctor ya tiene una cita en esa fecha y hora.", 409
    return None, None


@bp.get("")
def listar():
    filtro_fecha = request.args.get("fecha")
    query, params = SELECT_CITAS, []
    if filtro_fecha:
        query += " WHERE c.fecha = ?"
        params.append(filtro_fecha)
    query += " ORDER BY c.fecha, c.hora"
    with get_conn() as conn:
        filas = conn.execute(query, params).fetchall()
    return jsonify([dict(f) for f in filas])


@bp.post("")
def crear():
    data = request.get_json(silent=True)
    error, codigo = _validar(data)
    if error:
        return jsonify({"error": error}), codigo
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO citas (paciente_id, doctor_id, fecha, hora, motivo, estado) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            [int(data["paciente_id"]), int(data["doctor_id"]), data["fecha"], data["hora"],
             data.get("motivo", "").strip(), data.get("estado", "Programada")],
        )
    return jsonify({"id": cur.lastrowid}), 201


@bp.put("/<int:cid>")
def actualizar(cid):
    data = request.get_json(silent=True)
    error, codigo = _validar(data, cita_id=cid)
    if error:
        return jsonify({"error": error}), codigo
    with get_conn() as conn:
        cur = conn.execute(
            "UPDATE citas SET paciente_id=?, doctor_id=?, fecha=?, hora=?, motivo=?, estado=? "
            "WHERE id=?",
            [int(data["paciente_id"]), int(data["doctor_id"]), data["fecha"], data["hora"],
             data.get("motivo", "").strip(), data.get("estado", "Programada"), cid],
        )
    if cur.rowcount == 0:
        return jsonify({"error": "Cita no encontrada."}), 404
    return jsonify({"ok": True})


@bp.delete("/<int:cid>")
def eliminar(cid):
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM citas WHERE id=?", [cid])
    if cur.rowcount == 0:
        return jsonify({"error": "Cita no encontrada."}), 404
    return jsonify({"ok": True})
