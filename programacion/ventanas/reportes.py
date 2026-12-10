import csv
import tkinter as tk
from datetime import date, timedelta
from tkinter import filedialog, messagebox, ttk

from db import consultar, fecha, mostrar
from ventanas.estilo import BLANCO, boton, campos, etiqueta, pagina, colorear, configurar_tags
import functools
import mysql.connector
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from ventanas import graficas as g

def seguro(fn):
    @functools.wraps(fn)
    def envoltura(*a, **k):
        try:
            return fn(*a, **k)
        except ValueError as e:
            messagebox.showerror("Dato inválido", str(e))
        except mysql.connector.Error as e:
            messagebox.showerror("Error de base de datos", e.msg)
        except Exception as e:
            messagebox.showerror("Error", f"{type(e).__name__}: {e}")
    return envoltura
PERIODO = "WHERE m.fecha BETWEEN %s AND %s"
REPORTES = {   # nombre: (columnas, consulta, (gráfica, consulta de la gráfica o None = la del módulo Estadísticas))
    "Stock": (
        ("Insumo", "Categoría", "Stock físico", "Disponible", "Mínimo", "Estado"),
        """SELECT nombre, categoria, stock_fisico, stock_disponible, stock_min,
                  IF(stock_disponible < stock_min, 'Bajo mínimo', 'Suficiente')
           FROM v_stock ORDER BY nombre, categoria, id_insumo""",
        (g.stock, "SELECT nombre, stock_disponible, stock_min FROM v_stock"),
    ),
    "Reposición necesaria": (
        ("Insumo", "Categoría", "Disponible", "Mínimo", "Faltan", "Estado"),
        """SELECT nombre, categoria, stock_disponible, stock_min, stock_min - stock_disponible, 'Bajo mínimo'
           FROM v_stock WHERE stock_disponible < stock_min ORDER BY stock_min - stock_disponible DESC, nombre""",
        (g.stock, "SELECT nombre, stock_disponible, stock_min FROM v_stock WHERE stock_disponible < stock_min"),
    ),
    "Vencimientos": (
        ("Insumo", "Lote", "Unidades", "Vence", "Días restantes", "Estado"),
        """SELECT nombre, numero_lote, cantidad, vence, dias_restantes, estado
           FROM v_vencimientos WHERE cantidad > 0 AND dias_restantes <= 30
           ORDER BY vence, nombre, id_lote""",
        (g.vencimientos, None),
    ),
    "Movimientos": (
        ("Fecha", "Tipo", "Insumo", "Lote", "Unidades"),
        """SELECT m.fecha, m.tipo, i.nombre, l.numero_lote, m.cantidad
           FROM Movimiento m JOIN Lote l ON l.id_lote=m.id_lote
           JOIN Insumo i ON i.id_insumo=l.id_insumo
           WHERE m.fecha BETWEEN %s AND %s ORDER BY m.fecha, m.id_movimiento""",
        (g.movimientos, """SELECT CONCAT(YEAR(fecha), '-', LPAD(MONTH(fecha), 2, '0')) AS mes, tipo, SUM(cantidad)
                           FROM Movimiento WHERE fecha BETWEEN %s AND %s GROUP BY mes, tipo ORDER BY mes"""),
    ),
    "Residentes": (
        ("CI", "Residente", "Sexo", "Edad", "Ingreso", "Estado"),
        """SELECT ci, CONCAT(apellidos, ', ', nombre), sexo, TIMESTAMPDIFF(YEAR, fecha_nac, CURRENT_DATE()),
                  fecha_ingreso, IF(fecha_baja IS NULL, 'Activo', 'Dado de baja')
           FROM Residente ORDER BY apellidos, nombre""",
        (g.edades, None),
    ),
    "Historial clínico": (
        ("Residente", "Patología", "Fecha", "Responsable"),
        """SELECT CONCAT(r.apellidos, ', ', r.nombre), h.patologia, h.fecha, h.responsable
           FROM Historial h JOIN Residente r ON r.id_residente=h.id_residente
           ORDER BY h.fecha DESC, h.id_historial DESC""",
        (g.patologias, None),
    ),
    "Prescripciones": (
        ("Residente", "Medicamento", "Dosis", "Frecuencia"),
        """SELECT CONCAT(r.apellidos, ', ', r.nombre), i.nombre, p.dosis, p.frecuencia
           FROM Prescripcion p JOIN Residente r ON r.id_residente=p.id_residente
           JOIN Medicamento m ON m.id_medicamento=p.id_medicamento
           JOIN Insumo i ON i.id_insumo=m.id_insumo ORDER BY r.apellidos, r.nombre, i.nombre""",
        (g.recetas, None),
    ),
    "Proveedores": (
        ("Proveedor", "Teléfono", "Lotes", "Unidades en stock"),
        """SELECT p.nombre, IFNULL(p.telefono, ''), COUNT(l.id_lote), IFNULL(SUM(l.cantidad), 0)
           FROM Proveedor p LEFT JOIN Lote l ON l.id_proveedor=p.id_proveedor
           GROUP BY p.id_proveedor, p.nombre, p.telefono ORDER BY 4 DESC, p.nombre""",
        (g.proveedores, None),
    ),
}
DESCRIPCIONES = {
    "Stock": "Existencias por insumo y alerta de stock mínimo.",
    "Reposición necesaria": "Insumos por debajo del mínimo y cuántas unidades faltan.",
    "Vencimientos": "Lotes con existencias vencidas o que vencen en los próximos 30 días.",
    "Movimientos": "Entradas y salidas entre las dos fechas, ambas incluidas.",
    "Residentes": "Lista de residentes con edad, ingreso y si siguen activos.",
    "Historial clínico": "Registros clínicos, del más reciente al más antiguo.",
    "Prescripciones": "Medicamentos recetados a cada residente, con dosis y frecuencia.",
    "Proveedores": "Proveedores, cuántos lotes aportan y cuántas unidades hay en stock.",
}
SQL_GRAFICA = {fn: sql for _, (sql, fn, _d) in g.GRAFICAS.items()}   # consulta por defecto de cada gráfica


def periodo(desde, hasta):
    inicio, fin = fecha(desde), fecha(hasta)
    if inicio > fin:
        raise ValueError("La fecha inicial debe ser anterior o igual a la final.")
    return inicio, fin


def celda_csv(valor):
    # Evitar que una hoja de cálculo ejecute texto ingresado como fórmula.
    if isinstance(valor, str) and valor.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + valor
    if isinstance(valor, date):
        return valor.strftime("%d/%m/%Y")
    return valor


class Reportes(tk.Frame):
    def __init__(self, padre):
        super().__init__(padre)
        self.columnas = ()
        self.filas = []
        self.tipo_generado = None
        card = pagina(self, "Reportes")
        etiqueta(card, "Tipo de reporte").pack(anchor="w")
        self.tipo = ttk.Combobox(card, values=list(REPORTES), state="readonly", width=24)
        self.tipo.set("Stock")
        self.tipo.pack(anchor="w", pady=(5, 8))
        self.tipo.bind("<<ComboboxSelected>>", self.cambiar_tipo)
        self.descripcion = etiqueta(card, "")
        self.descripcion.pack(anchor="w")

        self.fechas = tk.Frame(card, bg=BLANCO)
        self.filtro = campos(self.fechas, [
            ("desde", "Desde (dd/mm/aaaa)"), ("hasta", "Hasta (dd/mm/aaaa)")
        ])
        hoy = date.today()
        for clave, dia in (("desde", hoy - timedelta(days=29)), ("hasta", hoy)):
            self.filtro[clave].insert(0, dia.strftime("%d/%m/%Y"))
            self.filtro[clave].bind("<KeyRelease>", self.invalidar)

        acciones = tk.Frame(card, bg=BLANCO)
        acciones.pack(fill="x", pady=12)
        boton(acciones, "Generar", self.generar).pack(side="left", padx=(0, 8))
        self.exportar_boton = boton(acciones, "Exportar CSV", self.exportar, sec=True)
        self.exportar_boton.pack(side="left", padx=(0, 8))
        self.png_boton = boton(acciones, "Guardar gráfica (PNG)", self.exportar_png, sec=True)
        self.png_boton.pack(side="left")
        self.estado = etiqueta(card, "")
        self.estado.pack(anchor="w", pady=(0, 5))

        pestanas = ttk.Notebook(card)
        pestanas.pack(fill="both", expand=True)
        area = tk.Frame(pestanas, bg=BLANCO)
        pestanas.add(area, text="  Tabla  ")
        panel = tk.Frame(pestanas, bg=BLANCO)
        pestanas.add(panel, text="  Gráfica  ")
        self.figura = Figure(figsize=(8.4, 3.5), dpi=90)
        self.lienzo = FigureCanvasTkAgg(self.figura, master=panel)
        self.lienzo.get_tk_widget().pack(fill="both", expand=True)
        self.interpretacion = tk.Label(panel, text="", justify="left", wraplength=760, anchor="w",
                                       bg="#DCE9FA", fg="#142139", font=("Segoe UI", 11), padx=12, pady=8)
        self.interpretacion.pack(fill="x")
        self.tabla = ttk.Treeview(area, show="headings", height=8)
        configurar_tags(self.tabla)
        vertical = ttk.Scrollbar(area, orient="vertical", command=self.tabla.yview)
        horizontal = ttk.Scrollbar(area, orient="horizontal", command=self.tabla.xview)
        self.tabla.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        vertical.pack(side="right", fill="y")
        horizontal.pack(side="bottom", fill="x")
        self.tabla.pack(fill="both", expand=True)
        self.cambiar_tipo()

    def refrescar(self):
        self.invalidar()

    def cambiar_tipo(self, _evento=None):
        tipo = self.tipo.get()
        self.descripcion.config(text=DESCRIPCIONES[tipo])
        if tipo == "Movimientos":
            self.fechas.pack(fill="x", after=self.descripcion)
        else:
            self.fechas.pack_forget()
        self.invalidar()

    def invalidar(self, _evento=None):
        self.filas = []
        self.tabla.delete(*self.tabla.get_children())
        self.exportar_boton.config(state="disabled")
        self.png_boton.config(state="disabled")
        self.figura.clear(); self.lienzo.draw(); self.interpretacion.config(text="")
        self.estado.config(text="Genera un reporte para ver los resultados.")

    @seguro
    def generar(self):
        self.invalidar()
        tipo = self.tipo.get()
        parametros = ()
        if tipo == "Movimientos":
            parametros = periodo(self.filtro["desde"].get(), self.filtro["hasta"].get())
        columnas, sql, (dibujar, sql_grafica) = REPORTES[tipo]
        filas = consultar(sql, parametros)
        self.tabla.configure(columns=columnas)
        for columna in columnas:
            self.tabla.heading(columna, text=columna)
            self.tabla.column(columna, width=115, minwidth=80)
        for fila in filas:
            valores, tags = mostrar(fila), ()
            if "Estado" in columnas:
                k = columnas.index("Estado")
                valores[k], tags = colorear(valores[k])
            self.tabla.insert("", "end", values=valores, tags=tags)
        self.tipo_generado, self.columnas, self.filas = tipo, columnas, filas
        if filas:
            self.exportar_boton.config(state="normal")
            self.estado.config(text=f"Registros: {len(filas)}")
        else:
            self.estado.config(text="No se encontraron registros.")
        self.graficar(dibujar, sql_grafica or SQL_GRAFICA.get(dibujar), parametros if sql_grafica else ())

    def graficar(self, dibujar, sql, parametros):
        self.figura.clear()
        try:
            texto, _ = dibujar(self.figura, consultar(sql, parametros))
            self.figura.tight_layout()
            self.png_boton.config(state="normal")
        except Exception as error:
            self.figura.clear()
            texto = f"No se pudo dibujar la gráfica: {error}"
        self.lienzo.draw()
        self.interpretacion.config(text=texto)

    def exportar_png(self):
        ruta = filedialog.asksaveasfilename(
            parent=self, title="Guardar gráfica", defaultextension=".png", filetypes=[("Imagen PNG", "*.png")],
            initialfile=f"grafica_{self.tipo_generado.lower().replace(' ', '_')}_{date.today().isoformat()}.png")
        if ruta:
            try:
                self.figura.savefig(ruta, dpi=150, bbox_inches="tight", facecolor="white")
                self.estado.config(text="Gráfica guardada como imagen PNG.")
            except OSError as error:
                messagebox.showerror("No se pudo guardar", str(error), parent=self)

    def exportar(self):
        if not self.filas:
            return
        ruta = filedialog.asksaveasfilename(
            parent=self, title="Exportar reporte", defaultextension=".csv",
            filetypes=[("Archivo CSV", "*.csv")],
            initialfile=f"reporte_{self.tipo_generado.lower()}_{date.today().isoformat()}.csv",
        )
        if not ruta:
            return
        try:
            with open(ruta, "w", encoding="utf-8-sig", newline="") as archivo:
                escritor = csv.writer(archivo, delimiter=";")
                escritor.writerow(self.columnas)
                escritor.writerows([celda_csv(valor) for valor in fila] for fila in self.filas)
        except OSError as error:
            messagebox.showerror("No se pudo exportar", str(error), parent=self)
            return
        self.estado.config(text=f"CSV exportado. Registros: {len(self.filas)}")