"""Módulo de citas médicas."""
from datetime import date
import tkinter as tk
from tkinter import messagebox, ttk

import api_client as api

ESTADOS = ["Programada", "Completada", "Cancelada"]
COLUMNAS = [
    ("fecha", "Fecha", 90),
    ("hora", "Hora", 60),
    ("paciente_nombre", "Paciente", 170),
    ("doctor_nombre", "Doctor", 170),
    ("especialidad", "Especialidad", 120),
    ("motivo", "Motivo", 180),
    ("estado", "Estado", 90),
]


class CitasFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=10)
        self.seleccionado = None
        self.pacientes = {}   # texto del combo -> id
        self.doctores = {}
        self._crear_formulario()
        self._crear_tabla()
        self.refrescar()

    def _crear_formulario(self):
        form = ttk.LabelFrame(self, text="Datos de la cita", padding=10)
        form.pack(fill="x")

        ttk.Label(form, text="Paciente").grid(row=0, column=0, sticky="w", pady=3)
        self.cmb_paciente = ttk.Combobox(form, state="readonly", width=35)
        self.cmb_paciente.grid(row=0, column=1, sticky="we", padx=8, pady=3)

        ttk.Label(form, text="Doctor").grid(row=0, column=2, sticky="w", pady=3)
        self.cmb_doctor = ttk.Combobox(form, state="readonly", width=35)
        self.cmb_doctor.grid(row=0, column=3, sticky="we", padx=8, pady=3)

        ttk.Label(form, text="Fecha (AAAA-MM-DD)").grid(row=1, column=0, sticky="w", pady=3)
        self.ent_fecha = ttk.Entry(form)
        self.ent_fecha.grid(row=1, column=1, sticky="we", padx=8, pady=3)

        ttk.Label(form, text="Hora (HH:MM)").grid(row=1, column=2, sticky="w", pady=3)
        self.ent_hora = ttk.Entry(form)
        self.ent_hora.grid(row=1, column=3, sticky="we", padx=8, pady=3)

        ttk.Label(form, text="Motivo").grid(row=2, column=0, sticky="w", pady=3)
        self.ent_motivo = ttk.Entry(form)
        self.ent_motivo.grid(row=2, column=1, sticky="we", padx=8, pady=3)

        ttk.Label(form, text="Estado").grid(row=2, column=2, sticky="w", pady=3)
        self.cmb_estado = ttk.Combobox(form, values=ESTADOS, state="readonly")
        self.cmb_estado.grid(row=2, column=3, sticky="we", padx=8, pady=3)

        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        botones = ttk.Frame(form)
        botones.grid(row=3, column=0, columnspan=4, pady=(8, 0), sticky="e")
        ttk.Button(botones, text="Nueva", command=self.limpiar).pack(side="left", padx=3)
        ttk.Button(botones, text="Guardar", command=self.guardar).pack(side="left", padx=3)
        ttk.Button(botones, text="Eliminar", command=self.eliminar).pack(side="left", padx=3)

        self.limpiar()

    def _crear_tabla(self):
        marco = ttk.Frame(self)
        marco.pack(fill="both", expand=True, pady=(10, 0))
        self.tabla = ttk.Treeview(marco, columns=[c for c, _, _ in COLUMNAS],
                                  show="headings", selectmode="browse")
        for clave, titulo, ancho in COLUMNAS:
            self.tabla.heading(clave, text=titulo)
            self.tabla.column(clave, width=ancho, anchor="w")
        scroll = ttk.Scrollbar(marco, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll.set)
        self.tabla.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar)
        self._citas = {}

    # ---- datos ----
    def refrescar(self):
        """Recarga combos y tabla (se llama al abrir la pestaña)."""
        try:
            pacientes = api.get("/pacientes")
            doctores = api.get("/doctores")
            citas = api.get("/citas")
        except api.ApiError as e:
            messagebox.showerror("Error", str(e))
            return

        self.pacientes = {f"{p['id']} - {p['nombre']}": p["id"] for p in pacientes}
        self.doctores = {f"{d['id']} - {d['nombre']} ({d['especialidad']})": d["id"]
                         for d in doctores}
        self.cmb_paciente["values"] = list(self.pacientes)
        self.cmb_doctor["values"] = list(self.doctores)

        self.tabla.delete(*self.tabla.get_children())
        self._citas = {c["id"]: c for c in citas}
        for c in citas:
            self.tabla.insert("", "end", iid=str(c["id"]),
                              values=[c.get(k) or "" for k, _, _ in COLUMNAS])

    def _texto_combo(self, mapa, id_buscado):
        for texto, valor in mapa.items():
            if valor == id_buscado:
                return texto
        return ""

    def _al_seleccionar(self, _evento=None):
        sel = self.tabla.selection()
        if not sel:
            return
        cita = self._citas[int(sel[0])]
        self.seleccionado = cita["id"]
        self.cmb_paciente.set(self._texto_combo(self.pacientes, cita["paciente_id"]))
        self.cmb_doctor.set(self._texto_combo(self.doctores, cita["doctor_id"]))
        for entrada, valor in ((self.ent_fecha, cita["fecha"]), (self.ent_hora, cita["hora"]),
                               (self.ent_motivo, cita["motivo"] or "")):
            entrada.delete(0, "end")
            entrada.insert(0, valor)
        self.cmb_estado.set(cita["estado"])

    def limpiar(self):
        self.seleccionado = None
        if hasattr(self, "tabla"):
            self.tabla.selection_remove(self.tabla.selection())
        self.cmb_paciente.set("")
        self.cmb_doctor.set("")
        for entrada in (self.ent_fecha, self.ent_hora, self.ent_motivo):
            entrada.delete(0, "end")
        self.ent_fecha.insert(0, date.today().isoformat())
        self.cmb_estado.set("Programada")

    def guardar(self):
        paciente_id = self.pacientes.get(self.cmb_paciente.get())
        doctor_id = self.doctores.get(self.cmb_doctor.get())
        datos = {
            "paciente_id": paciente_id,
            "doctor_id": doctor_id,
            "fecha": self.ent_fecha.get().strip(),
            "hora": self.ent_hora.get().strip(),
            "motivo": self.ent_motivo.get().strip(),
            "estado": self.cmb_estado.get() or "Programada",
        }
        try:
            if self.seleccionado is None:
                api.post("/citas", datos)
            else:
                api.put(f"/citas/{self.seleccionado}", datos)
        except api.ApiError as e:
            messagebox.showerror("Error", str(e))
            return
        self.limpiar()
        self.refrescar()

    def eliminar(self):
        if self.seleccionado is None:
            messagebox.showinfo("Aviso", "Seleccione una cita de la tabla.")
            return
        if not messagebox.askyesno("Confirmar", "¿Eliminar esta cita?"):
            return
        try:
            api.delete(f"/citas/{self.seleccionado}")
        except api.ApiError as e:
            messagebox.showerror("Error", str(e))
            return
        self.limpiar()
        self.refrescar()
