from ventanas.estilo import formulario
import tkinter as tk
from tkinter import ttk, messagebox
from db import transaccion, requerir, consultar, fecha

CAMPOS = [("ci", "Residente (CI)"), ("fecha", "Fecha de registro (dd/mm/aaaa)"),
          ("patologia", "Patología"), ("evolucion", "Evolución"),
          ("medicamento", "Medicamento (opcional)"), ("dosis", "Dosis"),
          ("frecuencia", "Frecuencia"), ("responsable", "Responsable")]


class Historial(tk.Frame):
    def __init__(self, padre):
        super().__init__(padre)
        self.e = formulario(self, 'Historial clínico', CAMPOS, self.registrar, 'Historial', {"medicamento":[]}, ())

    def refrescar(self):
        filas = consultar(
            "SELECT m.id_medicamento, i.nombre, c.nombre FROM Medicamento m "
            "JOIN Insumo i ON i.id_insumo=m.id_insumo "
            "JOIN Categoria c ON c.id_categoria=i.id_categoria ORDER BY i.nombre,m.id_medicamento"
        )
        self.medicamentos = {f"{nombre} | {categoria} | #{mid}": mid for mid, nombre, categoria in filas}
        selector = self.e["medicamento"]
        selector["values"] = ["", *self.medicamentos]
        if selector.get() not in self.medicamentos:
            selector.set("")

    def registrar(self):
        try:
            v = {k: e.get().strip() for k, e in self.e.items()}
            requerir(v, "ci", "fecha", "patologia", "responsable")
            if v["medicamento"]:
                requerir(v, "dosis", "frecuencia")
            elif v["dosis"] or v["frecuencia"]:
                raise ValueError("Seleccione un medicamento para registrar dosis o frecuencia.")
            dia = fecha(v["fecha"])
            with transaccion() as cur:
                cur.execute("SELECT id_residente, fecha_ingreso FROM Residente "
                            "WHERE ci=%s AND fecha_baja IS NULL FOR UPDATE", (v["ci"],))
                r = cur.fetchone()
                if not r:
                    raise ValueError("No existe un residente activo con esa CI")
                if dia < r[1]:
                    raise ValueError("La fecha clínica es anterior al ingreso.")
                cur.execute("INSERT INTO Historial (id_residente, patologia, evolucion, fecha, responsable) "
                            "VALUES (%s,%s,%s,%s,%s)",
                            (r[0], v["patologia"], v["evolucion"], dia, v["responsable"]))
                id_historial = cur.lastrowid
                if v["medicamento"]:
                    medicamento = self.medicamentos[v["medicamento"]]
                    cur.execute("INSERT INTO Prescripcion (id_historial, id_residente, id_medicamento, dosis, frecuencia) "
                                "VALUES (%s,%s,%s,%s,%s)",
                                (id_historial, r[0], medicamento, v["dosis"], v["frecuencia"]))
            messagebox.showinfo("Historial", "Registro guardado")
            for e in self.e.values():
                if isinstance(e, ttk.Combobox):
                    e.set("")
                else:
                    e.delete(0, "end")
        except Exception as error:
            messagebox.showerror("Error", str(error))