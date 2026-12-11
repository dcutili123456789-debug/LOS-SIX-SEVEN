import os
import subprocess
import sys
import tempfile
import tkinter as tk
from datetime import date, timedelta
from tkinter import filedialog, messagebox, ttk

from db import consultar, fecha, mostrar
from ventanas.estilo import BLANCO, boton, campos, etiqueta, pagina, colorear, configurar_tags
import functools
import mysql.connector
from matplotlib.figure import Figure
from matplotlib.backends.backend_pdf import PdfPages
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


def abrir_archivo(ruta):
    if sys.platform.startswith("win"):
        os.startfile(ruta)
    else:
        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", ruta])


def crear_pdf(ruta, titulo, columnas, filas, dibujar, datos_grafica, subtitulo=""):
    """PDF: página(s) con la tabla del reporte y, al final, la misma gráfica de Estadísticas."""
    por_pagina = 24
    with PdfPages(ruta) as pdf:
        bloques = [filas[i:i + por_pagina] for i in range(0, len(filas), por_pagina)] or [[]]
        for n, bloque in enumerate(bloques, 1):
            fig = Figure(figsize=(11.69, 8.27))          # A4 horizontal
            fig.text(.05, .93, f"Reporte: {titulo}", fontsize=17, fontweight="bold", color=g.TEXTO)
            fig.text(.05, .895, f"{subtitulo}Fecha: {date.today().strftime('%d/%m/%Y')}   |   Registros: {len(filas)}"
                     f"   |   Página {n} de {len(bloques)}", fontsize=9, color=g.GRIS)
            if bloque:
                tabla = fig.add_axes([.05, .06, .9, .8]).table(
                    cellText=[[str(v) for v in mostrar(f)] for f in bloque], colLabels=list(columnas),
                    loc="upper center", cellLoc="left")
                tabla.auto_set_font_size(False); tabla.set_fontsize(9); tabla.scale(1, 1.6)
                for (r, _), celda in tabla.get_celld().items():
                    celda.set_edgecolor("#D3DAE4")
                    if r == 0:
                        celda.set_facecolor(g.AZUL); celda.get_text().set_color("white"); celda.get_text().set_fontweight("bold")
                fig.axes[0].axis("off")
            else:
                fig.text(.5, .5, "No se encontraron registros.", ha="center", color=g.GRIS, fontsize=13)
            pdf.savefig(fig)
        fig = Figure(figsize=(11.69, 8.27))
        fig.text(.05, .93, f"Estadística: {titulo}", fontsize=17, fontweight="bold", color=g.TEXTO)
        try:
            texto, _ = dibujar(fig, datos_grafica)
            fig.tight_layout(rect=(0.03, 0.1, 0.97, 0.9))
        except Exception as error:
            fig.clear(); texto = f"No se pudo dibujar la gráfica: {error}"
        fig.text(.05, .04, texto, fontsize=11, color=g.TEXTO, wrap=True)
        pdf.savefig(fig)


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
            self.filtro[clave].bind("<KeyRelease>", self.al_cambiar_fecha)

        acciones = tk.Frame(card, bg=BLANCO)
        acciones.pack(fill="x", pady=12)
        self.imprimir_boton = boton(acciones, "Imprimir", self.imprimir)
        self.imprimir_boton.pack(side="left", padx=(0, 8))
        self.exportar_boton = boton(acciones, "Exportar PDF", self.exportar, sec=True)
        self.exportar_boton.pack(side="left")
        self.estado = etiqueta(card, "")
        self.estado.pack(anchor="w", pady=(0, 5))

        area = tk.Frame(card, bg=BLANCO)
        area.pack(fill="both", expand=True)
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
        self.generar()

    def cambiar_tipo(self, _evento=None):
        tipo = self.tipo.get()
        self.descripcion.config(text=DESCRIPCIONES[tipo])
        if tipo == "Movimientos":
            self.fechas.pack(fill="x", after=self.descripcion)
        else:
            self.fechas.pack_forget()
        self.generar()

    def al_cambiar_fecha(self, _evento=None):
        try:
            periodo(self.filtro["desde"].get(), self.filtro["hasta"].get())
        except ValueError:
            self.vaciar("Escribe un período válido (dd/mm/aaaa).")
            return
        self.generar()

    def vaciar(self, mensaje=""):
        self.filas = []
        self.tabla.delete(*self.tabla.get_children())
        self.exportar_boton.config(state="disabled")
        self.imprimir_boton.config(state="disabled")
        self.estado.config(text=mensaje)

    def parametros(self):
        if self.tipo.get() == "Movimientos":
            return periodo(self.filtro["desde"].get(), self.filtro["hasta"].get())
        return ()

    @seguro
    def generar(self):
        self.vaciar()
        tipo = self.tipo.get()
        parametros = self.parametros()
        columnas, sql, _ = REPORTES[tipo]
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
        self.imprimir_boton.config(state="normal")
        if filas:
            self.exportar_boton.config(state="normal")
            self.estado.config(text=f"Registros: {len(filas)}")
        else:
            self.estado.config(text="No se encontraron registros.")

    def armar_pdf(self, ruta):
        tipo = self.tipo_generado
        _, _, (dibujar, sql_grafica) = REPORTES[tipo]
        datos = consultar(sql_grafica or SQL_GRAFICA[dibujar], self.parametros() if sql_grafica else ())
        subtitulo = ""
        if tipo == "Movimientos":
            subtitulo = f"Período: {self.filtro['desde'].get()} a {self.filtro['hasta'].get()}   |   "
        crear_pdf(ruta, tipo, self.columnas, self.filas, dibujar, datos, subtitulo)

    def nombre_pdf(self):
        return f"reporte_{self.tipo_generado.lower().replace(' ', '_')}_{date.today().isoformat()}.pdf"

    @seguro
    def imprimir(self):
        if not self.tipo_generado:
            return
        ruta = os.path.join(tempfile.gettempdir(), self.nombre_pdf())
        self.armar_pdf(ruta)
        abrir_archivo(ruta)
        self.estado.config(text="Reporte con gráfica listo: imprímelo desde el visor de PDF.")

    @seguro
    def exportar(self):
        if not self.tipo_generado:
            return
        ruta = filedialog.asksaveasfilename(
            parent=self, title="Exportar reporte", defaultextension=".pdf",
            filetypes=[("Archivo PDF", "*.pdf")], initialfile=self.nombre_pdf())
        if not ruta:
            return
        try:
            self.armar_pdf(ruta)
        except OSError as error:
            messagebox.showerror("No se pudo exportar", str(error), parent=self)
            return
        self.estado.config(text="Reporte con gráfica exportado en PDF.")