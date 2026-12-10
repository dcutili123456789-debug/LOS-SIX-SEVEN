from ventanas.estilo import *
import tkinter as tk
from tkinter import ttk, messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from db import consultar
# calcular_edad se sigue importando desde aquí (residentes.py e historial.py)
from ventanas.graficas import (GRAFICAS, calcular_edad, coma, promedio, mediana, desviacion)


class Estadisticas(tk.Frame):
    def __init__(self, padre):
        super().__init__(padre)
        card = pagina(self, "Estadísticas")

        etiqueta(card, "Ver gráfica de").pack(anchor="w", pady=(0, 0))
        self.opcion = ttk.Combobox(card, values=list(GRAFICAS), state="readonly", width=40)
        self.opcion.set(next(iter(GRAFICAS)))
        self.opcion.pack(anchor="w")
        self.opcion.bind("<<ComboboxSelected>>", lambda e: self.refrescar())

        self.que_muestra = nota(card, "")
        self.que_muestra.pack(anchor="w", pady=(4, 0))

        self.figura = Figure(figsize=(8.4, 3.7), dpi=90)
        self.lienzo = FigureCanvasTkAgg(self.figura, master=card)
        self.lienzo.get_tk_widget().pack(fill="both", expand=True, pady=6)

        # interpretación en palabras de lo que muestra la gráfica
        self.interpretacion = tk.Label(card, text="", justify="left", wraplength=760, anchor="w",
                                       bg=AZUL_CLARO, fg=TEXTO, font=(FUENTE, 11), padx=12, pady=8)
        self.interpretacion.pack(fill="x")
        self.resumen = etiqueta(card, "", justify="left", wraplength=760)
        self.resumen.pack(anchor="w", pady=(6, 0))
        self.edades = etiqueta(card, "", justify="left", wraplength=760)
        self.edades.pack(anchor="w", pady=(4, 0))

    def refrescar(self):
        nombre = self.opcion.get()
        sql, dibujar, descripcion = GRAFICAS[nombre]
        try:
            filas = consultar(sql)
            nacimientos = consultar("SELECT fecha_nac FROM Residente WHERE fecha_baja IS NULL")
        except Exception as error:
            messagebox.showerror("Error", str(error))
            return

        self.que_muestra.config(text=descripcion)
        self.figura.clear()
        try:
            texto, valores = dibujar(self.figura, filas)
            self.figura.tight_layout()
        except Exception as error:
            self.figura.clear()
            texto, valores = f"No se pudo dibujar la gráfica: {error}", None
        self.lienzo.draw()
        self.interpretacion.config(text=texto)

        if valores:
            self.resumen.config(text=f"Valores mostrados → Total: {sum(valores)}   Promedio: {coma(promedio(valores))}   "
                                     f"Mediana: {coma(mediana(valores))}   "
                                     f"Desv. estándar: {coma(desviacion(valores))}")
        else:
            self.resumen.config(text="")

        edades = [calcular_edad(f[0]) for f in nacimientos]
        if edades:
            self.edades.config(text=f"Edad de los residentes activos → Promedio: {coma(promedio(edades))}   "
                                    f"Mediana: {mediana(edades)}   "
                                    f"Desv. estándar: {coma(desviacion(edades))}   "
                                    f"Mín: {min(edades)}   Máx: {max(edades)}")
        else:
            self.edades.config(text="Sin residentes registrados")