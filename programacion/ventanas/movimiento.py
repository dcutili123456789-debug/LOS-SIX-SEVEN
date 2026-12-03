from ventanas.estilo import formulario
import tkinter as tk
from tkinter import ttk, messagebox
from db import transaccion, requerir, consultar, fecha

CAMPOS = [("tipo", "Tipo (entrada o salida)"), ("lote", "Insumo y lote (muestra el stock)"),
          ("cantidad", "Cantidad"), ("ci", "Residente CI (solo salidas)"),
          ("fecha", "Fecha (dd/mm/aaaa)"), ("obs", "Observación / motivo (opcional)")]


class Movimiento(tk.Frame):
    def __init__(self, padre):
        super().__init__(padre)
        self.e = formulario(self, 'Movimiento', CAMPOS, self.registrar, 'Movimientos', {"tipo":["entrada","salida"],"lote":[]}, ("obs",))

    def refrescar(self):
        filas = consultar("SELECT l.id_lote, i.nombre, l.numero_lote, l.cantidad FROM Lote l "
                          "JOIN Insumo i ON i.id_insumo = l.id_insumo "
                          "WHERE l.vence IS NULL OR l.vence >= CURRENT_DATE() ORDER BY i.nombre,l.id_lote")
        opciones = [f"{a} | {b} | Lote {c} | stock {d}" for a, b, c, d in filas]
        self.e["lote"]["values"] = opciones
        if self.e["lote"].get() not in opciones:
            self.e["lote"].set("")

    def registrar(self):
        try:
            v = {k: e.get().strip() for k, e in self.e.items()}
            requerir(v, "tipo", "lote", "cantidad", "fecha")
            dia = fecha(v["fecha"])
            id_lote = int(v["lote"].split("|")[0])
            cantidad = int(v["cantidad"])
            if cantidad <= 0:
                raise ValueError("La cantidad debe ser positiva.")
            if v["tipo"] == "entrada" and v["ci"]:
                raise ValueError("La entrada no admite CI.")
            with transaccion() as cur:
                id_residente = None
                if v["tipo"] == "salida":
                    cur.execute("SELECT id_residente, fecha_ingreso FROM Residente "
                                "WHERE ci=%s AND fecha_baja IS NULL FOR UPDATE", (v["ci"],))
                    r = cur.fetchone()
                    if not r:
                        raise ValueError("No existe un residente activo con esa CI")
                    if dia < r[1]:
                        raise ValueError("La salida es anterior al ingreso del residente.")
                    id_residente = r[0]
                cur.execute("INSERT INTO Movimiento (id_lote, id_residente, tipo, cantidad, fecha, observacion) "
                            "VALUES (%s,%s,%s,%s,%s,%s)",
                            (id_lote, id_residente, v["tipo"], cantidad, dia, v["obs"]))
            messagebox.showinfo("Movimiento", "Movimiento registrado")
            for e in self.e.values():
                if isinstance(e, ttk.Combobox):
                    e.set("")
                else:
                    e.delete(0, "end")
            self.refrescar()
        except Exception as error:
            messagebox.showerror("Error", str(error))