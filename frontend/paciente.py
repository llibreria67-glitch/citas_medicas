"""Módulo de pacientes."""
import tkinter as tk
from tkinter import messagebox, ttk

import api_client as api

CAMPOS = [
    ("nombre", "Nombre completo"),
    ("cedula", "Cédula"),
    ("telefono", "Teléfono"),
    ("email", "Correo electrónico"),
    ("fecha_nacimiento", "Fecha de nacimiento (AAAA-MM-DD)"),
]


class PacienteFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=10)
        self.seleccionado = None
        self.entradas = {}
        self._crear_formulario()
        self._crear_tabla()
        self.refrescar()

    def _crear_formulario(self):
        form = ttk.LabelFrame(self, text="Datos del paciente", padding=10)
        form.pack(fill="x")
        for i, (clave, etiqueta) in enumerate(CAMPOS):
            ttk.Label(form, text=etiqueta).grid(row=i, column=0, sticky="w", pady=3)
            entrada = ttk.Entry(form, width=40)
            entrada.grid(row=i, column=1, sticky="we", padx=8, pady=3)
            self.entradas[clave] = entrada
        form.columnconfigure(1, weight=1)

        botones = ttk.Frame(form)
        botones.grid(row=len(CAMPOS), column=0, columnspan=2, pady=(8, 0), sticky="e")
        ttk.Button(botones, text="Nuevo", command=self.limpiar).pack(side="left", padx=3)
        ttk.Button(botones, text="Guardar", command=self.guardar).pack(side="left", padx=3)
        ttk.Button(botones, text="Eliminar", command=self.eliminar).pack(side="left", padx=3)

    def _crear_tabla(self):
        cols = [c for c, _ in CAMPOS]
        marco = ttk.Frame(self)
        marco.pack(fill="both", expand=True, pady=(10, 0))
        self.tabla = ttk.Treeview(marco, columns=cols, show="headings", selectmode="browse")
        for clave, etiqueta in CAMPOS:
            self.tabla.heading(clave, text=etiqueta.split(" (")[0])
            self.tabla.column(clave, width=130, anchor="w")
        scroll = ttk.Scrollbar(marco, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll.set)
        self.tabla.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar)

    # ---- acciones ----
    def refrescar(self):
        try:
            pacientes = api.get("/pacientes")
        except api.ApiError as e:
            messagebox.showerror("Error", str(e))
            return
        self.tabla.delete(*self.tabla.get_children())
        for p in pacientes:
            self.tabla.insert("", "end", iid=str(p["id"]),
                              values=[p.get(c) or "" for c, _ in CAMPOS])

    def _datos_formulario(self):
        return {c: self.entradas[c].get().strip() for c, _ in CAMPOS}

    def _al_seleccionar(self, _evento=None):
        sel = self.tabla.selection()
        if not sel:
            return
        self.seleccionado = int(sel[0])
        valores = self.tabla.item(sel[0], "values")
        for (clave, _), valor in zip(CAMPOS, valores):
            self.entradas[clave].delete(0, "end")
            self.entradas[clave].insert(0, valor)

    def limpiar(self):
        self.seleccionado = None
        self.tabla.selection_remove(self.tabla.selection())
        for entrada in self.entradas.values():
            entrada.delete(0, "end")
        self.entradas["nombre"].focus()

    def guardar(self):
        datos = self._datos_formulario()
        try:
            if self.seleccionado is None:
                api.post("/pacientes", datos)
            else:
                api.put(f"/pacientes/{self.seleccionado}", datos)
        except api.ApiError as e:
            messagebox.showerror("Error", str(e))
            return
        self.limpiar()
        self.refrescar()

    def eliminar(self):
        if self.seleccionado is None:
            messagebox.showinfo("Aviso", "Seleccione un paciente de la tabla.")
            return
        if not messagebox.askyesno("Confirmar", "¿Eliminar este paciente?"):
            return
        try:
            api.delete(f"/pacientes/{self.seleccionado}")
        except api.ApiError as e:
            messagebox.showerror("Error", str(e))
            return
        self.limpiar()
        self.refrescar()
