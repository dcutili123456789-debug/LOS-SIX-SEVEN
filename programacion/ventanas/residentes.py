from ventanas.estilo import *
import tkinter as tk
from tkinter import ttk
from db import transaccion, consultar, requerir, fecha, mostrar
from ventanas.estadisticas import calcular_edad

CAMPOS = [("ci", "CI"), ("ingreso", "Fecha de ingreso (dd/mm/aaaa)"),
          ("nombre", "Nombre(s)"), ("apellidos", "Apellido(s)"),
          ("nac", "Fecha de nacimiento (dd/mm/aaaa)"), ("sexo", "Sexo"),
          ("contacto", "Contacto familiar (nombre y teléfono)")]
OBLIGATORIOS = ("ci", "ingreso", "nombre", "apellidos", "nac", "sexo")
COLUMNAS = ["CI", "Nombre", "Sexo", "Ingreso", "Contacto familiar"]


class Residentes(tk.Frame):
    def __init__(self, padre):
        super().__init__(padre)
        self.e = formulario(self, 'Registro de residentes', CAMPOS, self.registrar, 'Residentes',
                            {"sexo": ["Femenino", "Masculino"]}, ("contacto",), OBLIGATORIOS, self.reiniciar_edad)
        self.sexo = self.e.pop("sexo")
        self.e["nac"].bind("<KeyRelease>", lambda ev: self.edad())
        etiqueta(self.card, "Últimos residentes registrados", fg=TEXTO, font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(16, 8))
        self.tabla = ttk.Treeview(self.card, columns=COLUMNAS, show="headings", height=3)
        for c in COLUMNAS:
            self.tabla.heading(c, text=c); self.tabla.column(c, width=120, minwidth=80)
        self.tabla.column("Nombre", width=220); self.tabla.column("Contacto familiar", width=240)
        self.tabla.pack(fill="x")

    def edad(self):
        e = self.e["nac"]
        try:
            texto = f"{e.texto_base} · edad: {calcular_edad(fecha(e.get()))} años"
        except ValueError:
            texto = e.texto_base
        e.etiqueta.config(text=texto)

    def reiniciar_edad(self):
        e = self.e["nac"]; e.etiqueta.config(text=e.texto_base)

    def refrescar(self):
        try:
            filas = consultar("SELECT ci, CONCAT(apellidos, ', ', nombre), sexo, fecha_ingreso, "
                              "IFNULL(contacto_familiar,'') FROM Residente ORDER BY id_residente DESC LIMIT 3")
        except Exception:
            return
        self.tabla.delete(*self.tabla.get_children())
        for fila in filas:
            self.tabla.insert("", "end", values=mostrar(fila))

    def registrar(self):
        try:
            v = {k: e.get().strip() for k, e in self.e.items()}
            requerir(v, "ci", "nombre", "apellidos", "nac", "ingreso")
            nacimiento, ingreso = fecha(v["nac"]), fecha(v["ingreso"])
            if ingreso < nacimiento or not self.sexo.get():
                raise ValueError("Revise la fecha de ingreso y seleccione el sexo.")
            with transaccion() as cur:
                cur.execute(
                    "INSERT INTO Residente (ci, nombre, apellidos, fecha_nac, sexo, fecha_ingreso, contacto_familiar) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s)",
                    (v["ci"], v["nombre"], v["apellidos"], nacimiento,
                     self.sexo.get(), ingreso, v["contacto"]))
            limpiar_campos({**self.e, "sexo": self.sexo})
            self.reiniciar_edad(); self.refrescar()
            aviso(self.mensaje, "Residente registrado")
        except Exception as error:
            texto = str(error)
            if "Duplicate" in texto:
                texto = "Ya existe un residente con esa CI."
            aviso(self.mensaje, texto, ok=False)