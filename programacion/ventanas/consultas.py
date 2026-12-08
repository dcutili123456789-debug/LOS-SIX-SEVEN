from ventanas.estilo import *
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import date
from db import consultar, fecha, mostrar, transaccion

ESTADO_LOTE = ("CASE WHEN l.vence IS NULL THEN 'Vigente' WHEN l.vence < CURRENT_DATE() THEN 'Vencido' "
               "WHEN l.vence <= DATE_ADD(CURRENT_DATE(), INTERVAL 30 DAY) THEN 'Próximo' ELSE 'Vigente' END")
CONSULTAS = {
    "Residentes": "SELECT id_residente, CONCAT(apellidos,', ',nombre), ci, IFNULL(contacto_familiar,''), sexo, IF(fecha_baja IS NULL,'Activo','Baja'), fecha_ingreso "
                  "FROM Residente WHERE ci LIKE %s OR nombre LIKE %s OR apellidos LIKE %s",
    "Historial": "SELECT h.id_historial, CONCAT(r.apellidos,', ',r.nombre), r.ci, h.patologia, h.responsable, h.fecha "
                 "FROM Historial h JOIN Residente r ON r.id_residente = h.id_residente "
                 "WHERE r.ci LIKE %s OR r.nombre LIKE %s OR h.patologia LIKE %s",
    "Insumos": "SELECT l.id_lote, i.nombre, c.nombre, l.numero_lote, l.cantidad, l.vence, " + ESTADO_LOTE + " "
               "FROM Lote l JOIN Insumo i ON i.id_insumo = l.id_insumo "
               "JOIN Categoria c ON c.id_categoria = i.id_categoria "
               "WHERE i.nombre LIKE %s OR l.numero_lote LIKE %s OR c.nombre LIKE %s",
    "Stock": "SELECT id_insumo, nombre, categoria, stock_fisico, stock_disponible, stock_min, "
             "IF(stock_disponible < stock_min,'Bajo mínimo','Suficiente') "
             "FROM v_stock WHERE nombre LIKE %s OR categoria LIKE %s OR CAST(id_insumo AS CHAR) LIKE %s",
    "Vencimientos": "SELECT id_lote,nombre,numero_lote,CONCAT(dias_restantes,' días'),estado,cantidad,vence "
                    "FROM v_vencimientos WHERE nombre LIKE %s OR numero_lote LIKE %s OR estado LIKE %s "
                    "ORDER BY vence,id_lote",
    "Movimientos": "SELECT m.id_movimiento, i.nombre, l.numero_lote, IFNULL(m.observacion,''), m.tipo, m.cantidad, m.fecha "
                   "FROM Movimiento m JOIN Lote l ON l.id_lote = m.id_lote "
                   "JOIN Insumo i ON i.id_insumo = l.id_insumo "
                   "WHERE i.nombre LIKE %s OR l.numero_lote LIKE %s OR m.tipo LIKE %s",
}
COLUMNAS = {
    "Residentes": ["Nombre", "CI", "Contacto familiar", "Sexo", "Estado", "Ingreso"],
    "Historial": ["Residente", "CI", "Patología", "Responsable", "Fecha"],
    "Insumos": ["Insumo", "Categoría", "Lote", "Cantidad", "Vence", "Estado"],
    "Stock": ["Insumo", "Categoría", "Stock físico", "Disponible", "Mínimo", "Estado"],
    "Vencimientos": ["Insumo", "Lote", "Días restantes", "Estado", "Cantidad", "Vence"],
    "Movimientos": ["Insumo", "Lote", "Observación", "Tipo", "Cantidad", "Fecha"],
}
EDICIONES = {
    "Residentes": ("Residente", "id_residente", "contacto_familiar", "Contacto familiar"),
    "Historial": ("Historial", "id_historial", "evolucion", "Evolución clínica"),
    "Insumos": ("Lote", "id_lote", "vence", "Vencimiento (dd/mm/aaaa)"),
}
PLACEHOLDER = "Vacío para ver todos"


class Consultas(tk.Frame):
    def __init__(self, padre):
        super().__init__(padre)
        card = pagina(self, 'Consultas · Residentes'); f = tk.Frame(card, bg=BLANCO); f.pack(fill='x')
        w = campos(f, [('donde', 'Consultar en'), ('texto', 'Buscar (CI, nombre, lote...)')], {'donde': list(CONSULTAS)})
        self.donde = w['donde']; self.texto = w['texto']; self.donde.set('Residentes')
        self.ph = False; self.poner_placeholder()
        self.texto.bind('<FocusIn>', self.quitar_placeholder)
        self.texto.bind('<FocusOut>', lambda e: self.poner_placeholder())
        self.texto.bind('<Return>', lambda e: self.buscar())
        controles = tk.Frame(card, bg=BLANCO); controles.pack(fill='x', pady=(12, 10))
        boton(controles, 'Buscar', self.buscar).pack(side='left', padx=(9, 12))
        self.editar_boton = boton(controles, 'Editar', self.editar, sec=True); self.editar_boton.pack(side='left', padx=(0, 12))
        self.baja_boton = boton(controles, 'Dar de baja', self.baja, sec=True); self.baja_boton.pack(side='left')
        self.contador = etiqueta(controles, ''); self.contador.pack(side='right', padx=9)
        self.donde.bind('<<ComboboxSelected>>', lambda e: self.buscar())
        self.resultado = None
        self.pie = tk.Frame(card, bg=BLANCO); self.pie.pack(side='bottom', fill='x')
        area = tk.Frame(card, bg=BLANCO); area.pack(fill='both', expand=True)
        self.tabla = ttk.Treeview(area, columns=COLUMNAS['Residentes'], show='headings', height=7)
        configurar_tags(self.tabla)
        y = ttk.Scrollbar(area, orient='vertical', command=self.tabla.yview)
        x = ttk.Scrollbar(area, orient='horizontal', command=self.tabla.xview)
        self.tabla.configure(yscrollcommand=y.set, xscrollcommand=x.set)
        y.pack(side='right', fill='y'); x.pack(side='bottom', fill='x'); self.tabla.pack(fill='both', expand=True)

    def poner_placeholder(self):
        if not self.texto.get():
            self.texto.insert(0, PLACEHOLDER); self.texto.config(fg=GRIS); self.ph = True

    def quitar_placeholder(self, _=None):
        if self.ph:
            self.texto.delete(0, 'end'); self.texto.config(fg=TEXTO); self.ph = False

    def termino(self):
        return '' if self.ph else self.texto.get().strip()

    def refrescar(self):
        self.buscar()

    def armar_pie(self, destino):
        for w in self.pie.winfo_children(): w.destroy()
        if destino == 'Residentes':
            caja = tk.Frame(self.pie, bg=FONDO, padx=16, pady=10); caja.pack(fill='x', pady=(10, 0))
            etiqueta(caja, 'Qué se puede editar y dar de baja', bg=FONDO, fg=TEXTO, font=(FUENTE, 11, 'bold')).pack(anchor='w')
            for t in ("Editar: Residentes → contacto familiar · Historial → evolución · Insumos → vencimiento del lote.",
                      "Dar de baja: Residente → se conserva su historial · Historial → solo si no tiene prescripciones · Lote → solo si está vacío.",
                      "Stock, Vencimientos y Movimientos son solo de lectura."):
                etiqueta(caja, t, bg=FONDO, fg=TEXTO, font=(FUENTE, 10)).pack(anchor='w')
        elif destino == 'Insumos':
            leyenda = tk.Frame(self.pie, bg=BLANCO); leyenda.pack(anchor='w', pady=(10, 6))
            for t, c in (('● Vigente', '#1E9E4A'), ('● Próximo (30 días o menos)', '#E07B00'), ('● Vencido', ROJO)):
                etiqueta(leyenda, t, fg=c, font=(FUENTE, 10, 'bold')).pack(side='left', padx=(0, 18))
            nota(self.pie, 'Un lote vencido no se puede mover: las salidas solo usan lotes vigentes.\n'
                           'Para ver el stock disponible por insumo y el estado "Bajo mínimo", consulte en «Stock».').pack(anchor='w')

    def buscar(self):
        try:
            if not self.texto.get() and self.focus_get() is not self.texto:
                self.ph = False; self.poner_placeholder()
            destino = self.donde.get()
            patron = f"%{self.termino()}%"
            self.resultado = None
            self.lbl_titulo.config(text=f"Consultas · {destino}")
            cols = COLUMNAS[destino]
            self.tabla.delete(*self.tabla.get_children())
            self.tabla.configure(columns=cols)
            for c in cols:
                self.tabla.heading(c, text=c); self.tabla.column(c, width=110, minwidth=75)
            filas = consultar(CONSULTAS[destino], (patron, patron, patron))
            k = cols.index('Estado') if 'Estado' in cols else None
            for identificador, *fila in filas:
                valores = mostrar(fila); tags = ()
                if k is not None:
                    valores[k], tags = colorear(valores[k])
                self.tabla.insert("", "end", iid=str(identificador), values=valores, tags=tags)
            n = len(filas)
            texto = f"{n} resultado{'' if n == 1 else 's'}"
            if destino == 'Residentes': texto += " · seleccione una fila para editar o dar de baja"
            elif destino == 'Insumos': texto += " · Editar cambia el vencimiento del lote"
            self.contador.config(text=texto)
            self.resultado = destino
            estado = "normal" if destino in EDICIONES else "disabled"
            self.editar_boton.config(state=estado); self.baja_boton.config(state=estado)
            self.armar_pie(destino)
        except Exception as error:
            messagebox.showerror("Error", str(error))

    def seleccionado(self):
        seleccion = self.tabla.selection()
        if self.resultado != self.donde.get() or not seleccion:
            raise ValueError("Seleccione un registro en los resultados de la consulta.")
        return int(seleccion[0])

    def editar(self):
        try:
            identificador = self.seleccionado()
            tabla, clave, campo, etiqueta_campo = EDICIONES[self.resultado]
            filas = consultar(f"SELECT {campo} FROM {tabla} WHERE {clave}=%s", (identificador,))
            if not filas:
                raise ValueError("El registro ya no existe.")
            anterior = filas[0][0]
            actual = mostrar((anterior,))[0]
            nuevo = simpledialog.askstring("Editar", etiqueta_campo, initialvalue=actual or "", parent=self)
            if nuevo is None:
                return
            nuevo = nuevo.strip() or None
            if campo == "vence":
                nuevo = fecha(nuevo or "", futura=True)
            with transaccion() as cur:
                cur.execute(f"UPDATE {tabla} SET {campo}=%s WHERE {clave}=%s AND {campo} <=> %s",
                            (nuevo or None, identificador, anterior))
                if not cur.rowcount and nuevo != anterior:
                    raise ValueError("El registro cambió. Vuelva a consultarlo.")
            self.buscar()
        except Exception as error:
            messagebox.showerror("Editar", str(error), parent=self)

    def baja(self):
        try:
            identificador = self.seleccionado()
            tabla, clave, _, _ = EDICIONES[self.resultado]
            mensaje = {
                "Residente": "¿Dar de baja al residente y conservar su historial?",
                "Historial": "¿Eliminar el registro clínico? Se conservará si tiene prescripciones.",
                "Lote": "¿Eliminar el lote vacío? Se conservará si tiene movimientos.",
            }[tabla]
            if not messagebox.askyesno("Dar de baja", mensaje, parent=self):
                return
            with transaccion() as cur:
                if tabla == "Residente":
                    cur.execute("UPDATE Residente SET fecha_baja=%s WHERE id_residente=%s AND fecha_baja IS NULL",
                                (date.today(), identificador))
                else:
                    condicion = " AND cantidad=0" if tabla == "Lote" else ""
                    cur.execute(f"DELETE FROM {tabla} WHERE {clave}=%s{condicion}", (identificador,))
                if cur.rowcount != 1:
                    raise ValueError("El registro ya se dio de baja o el lote todavía tiene stock.")
            self.buscar()
        except Exception as error:
            messagebox.showerror("Dar de baja", str(error), parent=self)