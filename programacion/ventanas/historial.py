from ventanas.estilo import *
import tkinter as tk
from tkinter import ttk
from db import transaccion, requerir, consultar, fecha
from ventanas.estadisticas import calcular_edad

FRECUENCIAS = ["Cada 4 horas", "Cada 6 horas", "Cada 8 horas", "Cada 12 horas", "Cada 24 horas",
               "Cada 48 horas", "Una vez por semana", "Solo si es necesario"]
CAMPOS = [("ci", "Residente (CI)"), ("confirmacion", "Residente (confirmación)"),
          ("fecha", "Fecha de registro (dd/mm/aaaa)"), ("responsable", "Responsable (usuario con sesión)"),
          ("patologia", "Patología"), ("evolucion", "Evolución")]


class Historial(tk.Frame):
    def __init__(self, padre):
        super().__init__(padre)
        self.usuario = self.winfo_toplevel().usuario
        self.medicamentos = {}; self._temporizador = None
        card = pagina(self, 'Historial clínico')
        f = tk.Frame(card, bg=BLANCO); f.pack(fill='x')
        self.e = campos(f, CAMPOS, completos=("patologia", "evolucion"),
                        obligatorios=("ci", "fecha", "responsable", "patologia"))
        bloque = tk.Frame(card, bg=AZUL_CLARO, padx=16, pady=10); bloque.pack(fill='x', pady=(12, 0))
        cab = tk.Frame(bloque, bg=AZUL_CLARO); cab.pack(fill='x')
        etiqueta(cab, 'Prescripción (opcional)', bg=AZUL_CLARO, fg=AZUL, font=(FUENTE, 12, 'bold')).pack(side='left')
        self.alerta = etiqueta(cab, '', bg=AZUL_CLARO, fg=NARANJA, font=(FUENTE, 10, 'bold')); self.alerta.pack(side='right')
        g = tk.Frame(bloque, bg=AZUL_CLARO); g.pack(fill='x')
        for i, peso in enumerate((5, 2, 3)): g.columnconfigure(i, weight=peso, uniform='p')
        for i, t in enumerate(("Medicamento", "Dosis", "Frecuencia")):
            etiqueta(g, t, bg=AZUL_CLARO).grid(row=0, column=i, sticky='w', padx=6, pady=(6, 3))
        self.med = ttk.Combobox(g, state='readonly', width=1); self.med.grid(row=1, column=0, sticky='ew', padx=6)
        self.dosis = entrada(g, width=1); self.dosis.grid(row=1, column=1, sticky='ew', padx=6, ipady=6)
        self.frec = ttk.Combobox(g, values=FRECUENCIAS, state='readonly', width=1); self.frec.grid(row=1, column=2, sticky='ew', padx=6)
        self.mensaje = acciones(card, self.registrar, lambda: self.winfo_toplevel().abrir_consulta('Historial'), self.limpiar)
        nota(card, "La prescripción no descuenta stock: la entrega se registra en Movimiento.").pack(anchor='w', pady=(6, 0))
        self.e['ci'].bind('<KeyRelease>', self.programar)
        self.med.bind('<<ComboboxSelected>>', self.stock)
        fijar(self.e['confirmacion'], ''); self.valores_por_defecto()

    def valores_por_defecto(self):
        fecha_e = self.e['fecha']
        if not fecha_e.get(): fecha_e.insert(0, hoy_texto())
        fijar(self.e['responsable'], self.usuario)

    def programar(self, _=None):
        if self._temporizador: self.after_cancel(self._temporizador)
        self._temporizador = self.after(400, self.confirmar)

    def confirmar(self):
        ci = self.e['ci'].get().strip()
        if not ci:
            fijar(self.e['confirmacion'], ''); return
        try:
            filas = consultar("SELECT nombre, apellidos, fecha_nac, fecha_baja FROM Residente WHERE ci=%s", (ci,))
        except Exception as error:
            fijar(self.e['confirmacion'], str(error)); return
        if not filas:
            texto = 'No existe un residente con esa CI'
        else:
            n, a, nac, baja = filas[0]
            texto = f"{a}, {n} · {calcular_edad(nac)} años · {'activo' if baja is None else 'dado de baja'}"
        fijar(self.e['confirmacion'], texto)

    def stock(self, _=None):
        sel = self.medicamentos.get(self.med.get())
        self.alerta.config(text='')
        if not sel: return
        try:
            f = consultar("SELECT stock_disponible, stock_min FROM v_stock WHERE id_insumo=%s", (sel[1],))
        except Exception:
            return
        if f and f[0][0] < f[0][1]:
            self.alerta.config(text=f"⚠ Stock bajo: {f[0][0]} disponibles (mínimo {f[0][1]})")

    def refrescar(self):
        self.usuario = self.winfo_toplevel().usuario; self.valores_por_defecto()
        try:
            filas = consultar("SELECT m.id_medicamento, i.nombre, m.principio_activo, m.forma, i.id_insumo "
                              "FROM Medicamento m JOIN Insumo i ON i.id_insumo=m.id_insumo "
                              "ORDER BY i.nombre, m.id_medicamento")
        except Exception as error:
            aviso(self.mensaje, str(error), ok=False); return
        self.medicamentos = {}
        for mid, nombre, principio, forma, iid in filas:
            detalle = ' · '.join(x for x in (principio, forma) if x)
            texto = f"{nombre} ({detalle})" if detalle else nombre
            if texto in self.medicamentos: texto = f"{texto} #{mid}"
            self.medicamentos[texto] = (mid, iid)
        self.med['values'] = ['', *self.medicamentos]
        if self.med.get() not in self.medicamentos:
            self.med.set(''); self.alerta.config(text='')

    def vaciar(self):
        for clave in ('ci', 'patologia', 'evolucion'): self.e[clave].delete(0, 'end')
        fijar(self.e['confirmacion'], '')
        self.med.set(''); self.frec.set(''); self.dosis.delete(0, 'end'); self.alerta.config(text='')
        self.e['fecha'].delete(0, 'end'); self.valores_por_defecto()

    def limpiar(self):
        self.vaciar(); aviso_borrar(self.mensaje)

    def registrar(self):
        try:
            v = {k: e.get().strip() for k, e in self.e.items()}
            v.update(medicamento=self.med.get().strip(), dosis=self.dosis.get().strip(),
                     frecuencia=self.frec.get().strip(), responsable=self.usuario)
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
                    medicamento = self.medicamentos[v["medicamento"]][0]
                    cur.execute("INSERT INTO Prescripcion (id_historial, id_residente, id_medicamento, dosis, frecuencia) "
                                "VALUES (%s,%s,%s,%s,%s)",
                                (id_historial, r[0], medicamento, v["dosis"], v["frecuencia"]))
            con_prescripcion = bool(v["medicamento"])
            self.vaciar()
            aviso(self.mensaje, "Registro guardado con 1 prescripción" if con_prescripcion else "Registro guardado")
        except Exception as error:
            aviso(self.mensaje, str(error), ok=False)