from ventanas.estilo import formulario
import tkinter as tk
from tkinter import messagebox
from db import transaccion, requerir, fecha

CAMPOS = [("nombre", "Insumo / medicamento"), ("descripcion", "Descripción"),
          ("categoria", "Categoría"), ("proveedor", "Proveedor"),
          ("lote", "N.º de lote"), ("cantidad", "Cantidad"),
          ("vence", "Fecha de vencimiento (dd/mm/aaaa)"),
          ("stock_min", "Stock mínimo (alerta)")]


def buscar_o_crear(cur, tabla, col_id, nombre):
    cur.execute(f"INSERT INTO {tabla} (nombre) VALUES (%s) "
                f"ON DUPLICATE KEY UPDATE {col_id}=LAST_INSERT_ID({col_id})", (nombre,))
    return cur.lastrowid


class Suministros(tk.Frame):
    def __init__(self, padre):
        super().__init__(padre)
        self.e = formulario(self, 'Suministros', CAMPOS, self.registrar, 'Insumos', {}, ())

    def refrescar(self):
        pass

    def registrar(self):
        try:
            v = {k: e.get().strip() for k, e in self.e.items()}
            requerir(v, "nombre", "categoria", "proveedor", "lote", "cantidad", "stock_min")
            cantidad, minimo = int(v["cantidad"]), int(v["stock_min"])
            if min(cantidad, minimo) < 0:
                raise ValueError("La cantidad y el mínimo deben ser no negativos.")
            es_medicamento = v["categoria"].lower() in ("medicamento", "medicamentos")
            vence = fecha(v["vence"], futura=True) if v["vence"] else None
            if es_medicamento and vence is None:
                raise ValueError("Indique el vencimiento del medicamento.")
            with transaccion() as cur:
                id_cat = buscar_o_crear(cur, "Categoria", "id_categoria", v["categoria"])
                id_prov = buscar_o_crear(cur, "Proveedor", "id_proveedor", v["proveedor"])
                cur.execute("INSERT INTO Insumo (nombre, descripcion, id_categoria, stock_min) "
                            "VALUES (%s,%s,%s,%s) ON DUPLICATE KEY UPDATE id_insumo=LAST_INSERT_ID(id_insumo)",
                            (v["nombre"], v["descripcion"], id_cat, minimo))
                id_insumo = cur.lastrowid
                if es_medicamento:
                    cur.execute("SELECT id_medicamento FROM Medicamento WHERE id_insumo=%s", (id_insumo,))
                    if not cur.fetchone():
                        cur.execute("INSERT INTO Medicamento (id_insumo) VALUES (%s)", (id_insumo,))
                cur.execute("INSERT INTO Lote (id_insumo, id_proveedor, numero_lote, cantidad, vence) "
                            "VALUES (%s,%s,%s,%s,%s)",
                            (id_insumo, id_prov, v["lote"], cantidad, vence))
            messagebox.showinfo("Suministros", "Insumo y lote registrados")
            for e in self.e.values():
                e.delete(0, "end")
        except Exception as error:
            messagebox.showerror("Error", str(error))