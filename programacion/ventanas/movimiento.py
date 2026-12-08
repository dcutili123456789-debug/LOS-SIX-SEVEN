from ventanas.estilo import *
import tkinter as tk
from db import transaccion, requerir, consultar, fecha

CAMPOS = [("tipo", "Tipo (entrada o salida)"), ("fecha", "Fecha (dd/mm/aaaa)"),
          ("lote", "Insumo y lote"), ("stock", "Stock del lote"),
          ("cantidad", "Cantidad"), ("despues", "Stock después del movimiento"),
          ("ci", "Residente CI (solo salidas)"), ("residente", "Residente (confirmación)"),
          ("obs", "Observación / motivo (opcional)")]


class Movimiento(tk.Frame):
    def __init__(self, padre):
        super().__init__(padre)
        self.lotes = {}; self._temporizador = None
        self.e = formulario(self, 'Movimiento', CAMPOS, self.registrar, 'Movimientos',
                            {"tipo": ["entrada", "salida"], "lote": []}, ("obs",),
                            ("tipo", "fecha", "lote", "cantidad", "ci"), self.iniciar)
        for clave in ("stock", "despues", "residente"): fijar(self.e[clave], "")
        nota(self.card, "La entrada suma a un lote existente y no lleva residente. Un lote nuevo se crea en Suministros.\n"
                        "La salida requiere residente activo, lote vigente y stock suficiente.").pack(anchor="w", pady=(12, 0))
        self.e["tipo"].bind("<<ComboboxSelected>>", self.cambiar_tipo)
        self.e["lote"].bind("<<ComboboxSelected>>", self.actualizar)
        self.e["cantidad"].bind("<KeyRelease>", self.actualizar)
        self.e["ci"].bind("<KeyRelease>", self.programar)
        self.iniciar()

    def iniciar(self):
        f = self.e["fecha"]; f.delete(0, "end"); f.insert(0, hoy_texto())
        self.e["ci"].config(state="normal")

    def cambiar_tipo(self, _=None):
        ci = self.e["ci"]; ci.config(state="normal")
        if self.e["tipo"].get() == "entrada":
            ci.delete(0, "end"); fijar(self.e["residente"], "")
            ci.config(state="disabled", disabledbackground=GRIS_CAMPO)
        self.actualizar()

    def actualizar(self, _=None):
        lote = self.lotes.get(self.e["lote"].get())
        if not lote:
            fijar(self.e["stock"], ""); fijar(self.e["despues"], ""); return
        _, disponible, vence = lote
        fijar(self.e["stock"], f"{disponible} unidades · " + (f"vence {vence:%d/%m/%Y}" if vence else "sin vencimiento"))
        tipo = self.e["tipo"].get()
        try:
            q = int(self.e["cantidad"].get())
        except ValueError:
            q = 0
        if q <= 0 or tipo not in ("entrada", "salida"):
            fijar(self.e["despues"], ""); return
        if tipo == "salida":
            texto = f"quedarán {disponible - q} unidades" if q <= disponible else f"stock insuficiente (hay {disponible})"
        else:
            texto = f"quedarán {disponible + q} unidades"
        fijar(self.e["despues"], texto)

    def programar(self, _=None):
        if self._temporizador: self.after_cancel(self._temporizador)
        self._temporizador = self.after(400, self.confirmar)

    def confirmar(self):
        ci = self.e["ci"].get().strip()
        if not ci:
            fijar(self.e["residente"], ""); return
        try:
            filas = consultar("SELECT nombre, apellidos, fecha_baja FROM Residente WHERE ci=%s", (ci,))
        except Exception as error:
            fijar(self.e["residente"], str(error)); return
        if not filas:
            texto = "No existe un residente con esa CI"
        else:
            n, a, baja = filas[0]; texto = f"{a}, {n} · {'activo' if baja is None else 'dado de baja'}"
        fijar(self.e["residente"], texto)

    def refrescar(self):
        try:
            filas = consultar("SELECT l.id_lote, i.nombre, l.numero_lote, l.cantidad, l.vence FROM Lote l "
                              "JOIN Insumo i ON i.id_insumo = l.id_insumo "
                              "WHERE l.vence IS NULL OR l.vence >= CURRENT_DATE() ORDER BY i.nombre, l.id_lote")
        except Exception as error:
            aviso(self.mensaje, str(error), ok=False); return
        self.lotes = {}
        for id_lote, nombre, numero, cantidad, vence in filas:
            texto = f"{nombre} · Lote {numero}"
            if texto in self.lotes: texto = f"{texto} #{id_lote}"
            self.lotes[texto] = (id_lote, cantidad, vence)
        self.e["lote"]["values"] = list(self.lotes)
        if self.e["lote"].get() not in self.lotes: self.e["lote"].set("")
        self.actualizar()

    def registrar(self):
        try:
            v = {k: e.get().strip() for k, e in self.e.items()}
            requerir(v, "tipo", "lote", "cantidad", "fecha")
            dia = fecha(v["fecha"])
            if v["lote"] not in self.lotes:
                raise ValueError("Seleccione un insumo y lote.")
            id_lote = self.lotes[v["lote"]][0]
            try:
                cantidad = int(v["cantidad"])
            except ValueError:
                raise ValueError("La cantidad debe ser un número entero.") from None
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
            limpiar_campos(self.e); self.iniciar(); self.refrescar()
            aviso(self.mensaje, "Movimiento registrado")
        except Exception as error:
            aviso(self.mensaje, str(error), ok=False)