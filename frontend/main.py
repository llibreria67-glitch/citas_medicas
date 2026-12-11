"""Ventana principal de la app de citas médicas (Tkinter).

Ejecutar (con el backend ya corriendo):  python main.py
"""
import tkinter as tk
from tkinter import messagebox, ttk

import api_client as api
from citas import CitasFrame
from doctor import DoctorFrame
from paciente import PacienteFrame


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gestión de Citas Médicas")
        self.geometry("980x640")
        self.minsize(820, 520)

        ttk.Label(self, text="Gestión de Citas Médicas",
                  font=("Segoe UI", 16, "bold")).pack(pady=(10, 0))

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.modulos = {
            "Citas": CitasFrame(self.notebook),
            "Pacientes": PacienteFrame(self.notebook),
            "Doctores": DoctorFrame(self.notebook),
        }
        for nombre, frame in self.modulos.items():
            self.notebook.add(frame, text=nombre)

        # Al cambiar de pestaña se recargan los datos (p. ej. nuevos pacientes en Citas)
        self.notebook.bind("<<NotebookTabChanged>>", self._al_cambiar_pestana)

        self.estado = ttk.Label(self, text="", anchor="w")
        self.estado.pack(fill="x", padx=10, pady=(0, 6))
        self._verificar_servidor()

    def _al_cambiar_pestana(self, _evento=None):
        nombre = self.notebook.tab(self.notebook.select(), "text")
        self.modulos[nombre].refrescar()

    def _verificar_servidor(self):
        try:
            api.get("/salud")
            self.estado.config(text="Conectado al servidor ✔")
        except api.ApiError as e:
            self.estado.config(text="Sin conexión con el servidor ✖")
            messagebox.showwarning("Servidor no disponible", str(e))


if __name__ == "__main__":
    App().mainloop()
