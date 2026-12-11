"""Conexión y creación de la base de datos SQLite."""
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "citas_medicas.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS pacientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                cedula TEXT NOT NULL UNIQUE,
                telefono TEXT,
                email TEXT,
                fecha_nacimiento TEXT
            );

            CREATE TABLE IF NOT EXISTS doctores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                especialidad TEXT NOT NULL,
                telefono TEXT,
                email TEXT
            );

            CREATE TABLE IF NOT EXISTS citas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                paciente_id INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                fecha TEXT NOT NULL,
                hora TEXT NOT NULL,
                motivo TEXT,
                estado TEXT NOT NULL DEFAULT 'Programada',
                FOREIGN KEY (paciente_id) REFERENCES pacientes(id),
                FOREIGN KEY (doctor_id) REFERENCES doctores(id)
            );
            """
        )
