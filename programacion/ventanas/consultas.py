from ventanas.estilo import *
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox, simpledialog
from datetime import date
from db import consultar, fecha, mostrar, transaccion

CONSULTAS = {
    "Residentes": "SELECT id_residente, CONCAT(nombre,' ',apellidos), ci, IFNULL(contacto_familiar,''), sexo, IF(fecha_baja IS NULL,'Activo','Baja'), fecha_ingreso "
                  "FROM Residente WHERE ci LIKE %s OR nombre LIKE %s OR apellidos LIKE %s",
    "Historial": "SELECT h.id_historial, CONCAT(r.nombre,' ',r.apellidos), r.ci, h.patologia, h.responsable, '', h.fecha "
                 "FROM Historial h JOIN Residente r ON r.id_residente = h.id_residente "
                 "WHERE r.ci LIKE %s OR r.nombre LIKE %s OR h.patologia LIKE %s",
    "Insumos": "SELECT l.id_lote, i.nombre, l.numero_lote, c.nombre, '', l.cantidad, l.vence "
               "FROM Lote l JOIN Insumo i ON i.id_insumo = l.id_insumo "
               "JOIN Categoria c ON c.id_categoria = i.id_categoria "
               "WHERE i.nombre LIKE %s OR l.numero_lote LIKE %s OR c.nombre LIKE %s",
    "Stock": "SELECT id_insumo,nombre,id_insumo,categoria, "
             "IF(stock_disponible < stock_min,'Bajo mínimo','Disponible'),stock_disponible,NULL "
             "FROM v_stock WHERE nombre LIKE %s OR categoria LIKE %s OR CAST(id_insumo AS CHAR) LIKE %s",
    "Vencimientos": "SELECT id_lote,nombre,numero_lote,CONCAT(dias_restantes,' días'),estado,cantidad,vence "
                    "FROM v_vencimientos WHERE nombre LIKE %s OR numero_lote LIKE %s OR estado LIKE %s "
                    "ORDER BY vence,id_lote",
    "Movimientos": "SELECT m.id_movimiento, i.nombre, l.numero_lote, IFNULL(m.observacion,''), m.tipo, m.cantidad, m.fecha "
                   "FROM Movimiento m JOIN Lote l ON l.id_lote = m.id_lote "
                   "JOIN Insumo i ON i.id_insumo = l.id_insumo "
                   "WHERE i.nombre LIKE %s OR l.numero_lote LIKE %s OR m.tipo LIKE %s",
}
EDICIONES = {
    "Residentes": ("Residente", "id_residente", "contacto_familiar", "Contacto familiar"),
    "Historial": ("Historial", "id_historial", "evolucion", "Evolución clínica"),
    "Insumos": ("Lote", "id_lote", "vence", "Vencimiento (dd/mm/aaaa)"),
}
COLUMNAS = ["Nombre / Insumo", "CI / Lote", "Detalle", "Tipo", "Cantidad", "Fecha"]


class Consultas(tk.Frame):
    def __init__(self, padre):
        super().__init__(padre)
        card=pagina(self,'Consultas'); f=tk.Frame(card,bg=BLANCO); f.pack(fill='x')
        w=campos(f,[('donde','Consultar en'),('texto','Buscar (CI, nombre, lote...)')],{'donde':list(CONSULTAS)})
        self.donde=w['donde']; self.texto=w['texto']; self.donde.set('Residentes')
        boton(card,'Buscar',self.buscar).pack(anchor='w',padx=9,pady=18)
        controles = tk.Frame(card, bg=BLANCO)
        controles.pack(anchor="w", padx=9, pady=(0, 10))
        self.editar_boton = boton(controles, "Editar", self.editar, sec=True)
        self.editar_boton.pack(side="left", padx=(0, 8))
        self.baja_boton = boton(controles, "Dar de baja", self.baja, sec=True)
        self.baja_boton.pack(side="left")
        self.donde.bind("<<ComboboxSelected>>", lambda event: self.buscar())
        self.resultado = None
        area=tk.Frame(card,bg=BLANCO); area.pack(fill='both',expand=True)
        self.tabla=ttk.Treeview(area,columns=COLUMNAS,show='headings',height=10)
        for c in COLUMNAS:
            self.tabla.heading(c,text=c); self.tabla.column(c,width=105,minwidth=75)
        y=ttk.Scrollbar(area,orient='vertical',command=self.tabla.yview); x=ttk.Scrollbar(area,orient='horizontal',command=self.tabla.xview)
        self.tabla.configure(yscrollcommand=y.set,xscrollcommand=x.set)
        y.pack(side='right',fill='y'); x.pack(side='bottom',fill='x'); self.tabla.pack(fill='both',expand=True)
        self.texto.bind('<Return>',lambda e:self.buscar())

    def refrescar(self):
        self.buscar()

    def buscar(self):
        try:
            destino = self.donde.get()
            patron = f"%{self.texto.get().strip()}%"
            self.resultado = None
            self.tabla.delete(*self.tabla.get_children())
            filas = consultar(CONSULTAS[destino], (patron, patron, patron))
            for identificador, *fila in filas:
                self.tabla.insert("", "end", iid=str(identificador), values=mostrar(fila))
            self.resultado = destino
            estado = "normal" if destino in EDICIONES else "disabled"
            self.editar_boton.config(state=estado)
            self.baja_boton.config(state=estado)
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
