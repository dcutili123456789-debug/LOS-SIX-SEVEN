from ventanas.estilo import *
import tkinter as tk
from datetime import date, timedelta
from tkinter import ttk, messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from db import consultar
# calcular_edad se sigue importando desde aquí (residentes.py e historial.py)
from ventanas.graficas import calcular_edad
from ventanas.reportes import REPORTES, DESCRIPCIONES, SQL_GRAFICA, periodo


class Estadisticas(tk.Frame):
    """Mismos apartados que Reportes: cada reporte tiene aquí su gráfica."""

    def __init__(self, padre):
        super().__init__(padre)
        card = pagina(self, "Estadísticas")

        etiqueta(card, "Estadística de").pack(anchor="w")
        self.opcion = ttk.Combobox(card, values=list(REPORTES), state="readonly", width=24)
        self.opcion.set("Stock")
        self.opcion.pack(anchor="w", pady=(5, 0))
        self.opcion.bind("<<ComboboxSelected>>", self.cambiar)

        self.que_muestra = nota(card, "")
        self.que_muestra.pack(anchor="w", pady=(4, 0))

        self.fechas = tk.Frame(card, bg=BLANCO)
        self.filtro = campos(self.fechas, [("desde", "Desde (dd/mm/aaaa)"), ("hasta", "Hasta (dd/mm/aaaa)")])
        hoy = date.today()
        for clave, dia in (("desde", hoy - timedelta(days=29)), ("hasta", hoy)):
            self.filtro[clave].insert(0, dia.strftime("%d/%m/%Y"))
            self.filtro[clave].bind("<KeyRelease>", lambda e: self.refrescar(silencioso=True))

        self.figura = Figure(figsize=(8.4, 3.9), dpi=90)
        self.lienzo = FigureCanvasTkAgg(self.figura, master=card)
        self.lienzo.get_tk_widget().pack(fill="both", expand=True, pady=6)

        self.interpretacion = tk.Label(card, text="", justify="left", wraplength=760, anchor="w",
                                       bg=AZUL_CLARO, fg=TEXTO, font=(FUENTE, 11), padx=12, pady=8)
        self.interpretacion.pack(fill="x")

    def cambiar(self, _evento=None):
        if self.opcion.get() == "Movimientos":
            self.fechas.pack(fill="x", after=self.que_muestra)
        else:
            self.fechas.pack_forget()
        self.refrescar()

    def refrescar(self, silencioso=False):
        tipo = self.opcion.get()
        _, _, (dibujar, sql_grafica) = REPORTES[tipo]
        self.que_muestra.config(text=DESCRIPCIONES[tipo])
        try:
            parametros = ()
            if tipo == "Movimientos":
                self.fechas.pack(fill="x", after=self.que_muestra)
                parametros = periodo(self.filtro["desde"].get(), self.filtro["hasta"].get())
            filas = consultar(sql_grafica or SQL_GRAFICA[dibujar], parametros if sql_grafica else ())
        except ValueError as error:
            if not silencioso:
                messagebox.showerror("Dato inválido", str(error))
            return
        except Exception as error:
            messagebox.showerror("Error", str(error))
            return
        self.figura.clear()
        try:
            texto, _ = dibujar(self.figura, filas)
            self.figura.tight_layout()
        except Exception as error:
            self.figura.clear()
            texto = f"No se pudo dibujar la gráfica: {error}"
        self.lienzo.draw()
        self.interpretacion.config(text=texto)