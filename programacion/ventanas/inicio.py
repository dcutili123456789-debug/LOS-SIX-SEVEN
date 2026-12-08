from ventanas.estilo import *
import tkinter as tk
from tkinter import ttk, messagebox
from db import consultar

COLUMNAS = ["Insumo", "Alerta", "Detalle", "Estado"]


class Inicio(tk.Frame):
    def __init__(self, padre):
        super().__init__(padre)
        card = pagina(self, "Inicio")
        fila = tk.Frame(card, bg=BLANCO); fila.pack(fill='x', pady=(0, 18))
        self.tarjetas = {}
        for i, (clave, texto, fondo, color) in enumerate([
            ("residentes", "Residentes activos", "#DCE9FA", AZUL),
            ("bajo", "Insumos bajo el mínimo", "#FFF3D6", NARANJA),
            ("proximos", "Lotes próximos a vencer", "#FFF3D6", NARANJA),
            ("vencidos", "Lotes vencidos con unidades", "#FCE8E8", ROJO)]):
            fila.columnconfigure(i, weight=1, uniform='t')
            t = tk.Frame(fila, bg=fondo, pady=16); t.grid(row=0, column=i, sticky='ew', padx=6)
            n = tk.Label(t, text="0", bg=fondo, fg=color, font=(FUENTE, 30, 'bold')); n.pack()
            tk.Label(t, text=texto, bg=fondo, fg=color, font=(FUENTE, 10)).pack()
            self.tarjetas[clave] = n
        etiqueta(card, "Alertas de inventario", fg=TEXTO, font=(FUENTE, 14, 'bold')).pack(anchor='w', pady=(0, 8))
        self.tabla = ttk.Treeview(card, columns=COLUMNAS, show='headings', height=5)
        for c in COLUMNAS:
            self.tabla.heading(c, text=c); self.tabla.column(c, width=150, minwidth=90)
        self.tabla.column("Detalle", width=300)
        self.tabla.tag_configure('rojo', foreground=ROJO); self.tabla.tag_configure('naranja', foreground='#E07B00')
        self.tabla.pack(fill='x')
        etiqueta(card, "Accesos rápidos", fg=TEXTO, font=(FUENTE, 14, 'bold')).pack(anchor='w', pady=(18, 8))
        acc = tk.Frame(card, bg=BLANCO); acc.pack(fill='x')
        ir = lambda n: self.winfo_toplevel().ir(n)
        for i, (texto, destino) in enumerate([("Registrar residente", "Residentes"),
                                              ("Registrar historial", "Historial"),
                                              ("Registrar movimiento", "Movimiento")]):
            acc.columnconfigure(i, weight=1, uniform='a')
            boton(acc, texto, lambda d=destino: ir(d), sec=i > 0).grid(row=0, column=i, sticky='ew', padx=6)

    def refrescar(self):
        try:
            activos = consultar("SELECT COUNT(*) FROM Residente WHERE fecha_baja IS NULL")[0][0]
            bajo = consultar("SELECT nombre, stock_disponible, stock_min FROM v_stock "
                             "WHERE stock_disponible < stock_min ORDER BY nombre")
            venc = consultar("SELECT nombre, numero_lote, cantidad, vence, dias_restantes, estado "
                             "FROM v_vencimientos WHERE cantidad > 0 AND estado IN ('Próximo','Vencido') "
                             "ORDER BY vence, nombre")
        except Exception as error:
            messagebox.showerror("Error", str(error)); return
        self.tabla.delete(*self.tabla.get_children())
        for nombre, disp, minimo in bajo:
            self.tabla.insert("", "end", values=(nombre, "Stock", f"Disponible {disp} · mínimo {minimo}", "● Bajo mínimo"), tags=('rojo',))
        proximos = vencidos = 0
        for nombre, lote, cant, vence, dias, estado in venc:
            dia = vence.strftime("%d/%m/%Y")
            if estado == "Vencido":
                vencidos += 1
                self.tabla.insert("", "end", values=(nombre, f"Lote {lote}", f"Venció el {dia} · {cant} unidades", "● Vencido"), tags=('rojo',))
            else:
                proximos += 1
                self.tabla.insert("", "end", values=(nombre, f"Lote {lote}", f"Vence el {dia} ({dias} días)", "● Próximo"), tags=('naranja',))
        for clave, valor in (("residentes", activos), ("bajo", len(bajo)), ("proximos", proximos), ("vencidos", vencidos)):
            self.tarjetas[clave].config(text=str(valor))