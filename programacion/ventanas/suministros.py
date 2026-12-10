from ventanas.estilo import *
import tkinter as tk
from db import transaccion, requerir, consultar, fecha

CATEGORIAS_BASE = ["Medicamento", "Curación", "Higiene", "Equipo médico", "Otros"]
# Siempre aparecen en la lista; se crean en la base de datos la primera vez que se usan
PROVEEDORES_BASE = ["Droguería Central", "Distribuidora Médica Andina", "Farmacia Santa Rita",
                    "Droguería Illimani", "Insumos Médicos del Altiplano",
                    "Distribuidora Hospitalaria Sopocachi", "Farmacia Cruz del Sur"]


def buscar_o_crear(cur, tabla, col_id, nombre):
    cur.execute(f"INSERT INTO {tabla} (nombre) VALUES (%s) "
                f"ON DUPLICATE KEY UPDATE {col_id}=LAST_INSERT_ID({col_id})", (nombre,))
    return cur.lastrowid


class Suministros(tk.Frame):
    def __init__(self, padre):
        super().__init__(padre)
        card = pagina(self, 'Suministros · Registrar insumo o medicamento')
        f1 = tk.Frame(card, bg=BLANCO); f1.pack(fill='x')
        self.e = campos(f1, [("nombre", "Insumo / medicamento"), ("descripcion", "Descripción"),
                             ("categoria", "Categoría"), ("proveedor", "Proveedor")],
                        {"categoria": [], "proveedor": []}, (), ("nombre", "categoria", "proveedor"),
                        ("categoria", "proveedor"))
        bloque = tk.Frame(card, bg=AZUL_CLARO, padx=16, pady=10); bloque.pack(fill='x', pady=(10, 4))
        etiqueta(bloque, 'Datos del medicamento (solo si la categoría es Medicamento)', bg=AZUL_CLARO, fg=AZUL,
                 font=(FUENTE, 12, 'bold')).pack(anchor='w')
        g = tk.Frame(bloque, bg=AZUL_CLARO); g.pack(fill='x')
        for i in range(2): g.columnconfigure(i, weight=1, uniform='m')
        etiqueta(g, 'Principio activo (opcional)', bg=AZUL_CLARO).grid(row=0, column=0, sticky='w', padx=6, pady=(6, 3))
        etiqueta(g, 'Forma (comprimido, jarabe, ampolla...)', bg=AZUL_CLARO).grid(row=0, column=1, sticky='w', padx=6, pady=(6, 3))
        self.principio = entrada(g, width=1); self.principio.grid(row=1, column=0, sticky='ew', padx=6, ipady=6)
        self.forma = entrada(g, width=1); self.forma.grid(row=1, column=1, sticky='ew', padx=6, ipady=6)
        f2 = tk.Frame(card, bg=BLANCO); f2.pack(fill='x')
        self.e.update(campos(f2, [("lote", "N.º de lote"), ("vence", "Fecha de vencimiento (dd/mm/aaaa)"),
                                  ("cantidad", "Cantidad inicial del lote"), ("stock_min", "Stock mínimo (alerta)")],
                             obligatorios=("lote", "vence", "cantidad", "stock_min")))
        self.mensaje = acciones(card, self.registrar, lambda: self.winfo_toplevel().abrir_consulta('Insumos'), self.limpiar)
        self.e['categoria'].bind('<<ComboboxSelected>>', self.alternar)
        self.e['categoria'].bind('<KeyRelease>', self.alternar)
        self.alternar()

    def es_medicamento(self):
        return self.e['categoria'].get().strip().lower() in ('medicamento', 'medicamentos')

    def alternar(self, _=None):
        estado = 'normal' if self.es_medicamento() else 'disabled'
        for w in (self.principio, self.forma):
            w.config(state=estado, disabledbackground=GRIS_CAMPO)

    def refrescar(self):
        try:
            guardadas = [r[0] for r in consultar("SELECT nombre FROM Categoria ORDER BY nombre")]
            extra = [c for c in guardadas if c.lower() not in (b.lower() for b in CATEGORIAS_BASE)]
            self.e['categoria']['values'] = CATEGORIAS_BASE + extra
            guardados = [r[0] for r in consultar("SELECT nombre FROM Proveedor ORDER BY nombre")]
            base = [p for p in PROVEEDORES_BASE if p.lower() not in (g.lower() for g in guardados)]
            self.e['proveedor']['values'] = sorted(guardados + base, key=str.lower)
        except Exception as error:
            self.e['categoria']['values'] = CATEGORIAS_BASE
            self.e['proveedor']['values'] = sorted(PROVEEDORES_BASE, key=str.lower)
            aviso(self.mensaje, str(error), ok=False)

    def vaciar(self):
        limpiar_campos({**self.e, 'principio': self.principio, 'forma': self.forma})
        self.alternar()

    def limpiar(self):
        self.vaciar(); aviso_borrar(self.mensaje)

    def registrar(self):
        try:
            v = {k: e.get().strip() for k, e in self.e.items()}
            requerir(v, "nombre", "categoria", "proveedor", "lote", "vence", "cantidad", "stock_min")
            try:
                cantidad, minimo = int(v["cantidad"]), int(v["stock_min"])
            except ValueError:
                raise ValueError("La cantidad y el stock mínimo deben ser números enteros.") from None
            if min(cantidad, minimo) < 0:
                raise ValueError("La cantidad y el mínimo deben ser no negativos.")
            vence = fecha(v["vence"], futura=True)
            es_med = self.es_medicamento()
            principio = self.principio.get().strip() or None
            forma = self.forma.get().strip() or None
            with transaccion() as cur:
                id_cat = buscar_o_crear(cur, "Categoria", "id_categoria", v["categoria"])
                id_prov = buscar_o_crear(cur, "Proveedor", "id_proveedor", v["proveedor"])
                cur.execute("INSERT INTO Insumo (nombre, descripcion, id_categoria, stock_min) "
                            "VALUES (%s,%s,%s,%s) ON DUPLICATE KEY UPDATE id_insumo=LAST_INSERT_ID(id_insumo)",
                            (v["nombre"], v["descripcion"], id_cat, minimo))
                id_insumo = cur.lastrowid
                if es_med:
                    cur.execute("SELECT id_medicamento FROM Medicamento WHERE id_insumo=%s", (id_insumo,))
                    if not cur.fetchone():
                        cur.execute("INSERT INTO Medicamento (id_insumo, principio_activo, forma) VALUES (%s,%s,%s)",
                                    (id_insumo, principio, forma))
                cur.execute("INSERT INTO Lote (id_insumo, id_proveedor, numero_lote, cantidad, vence) "
                            "VALUES (%s,%s,%s,%s,%s)",
                            (id_insumo, id_prov, v["lote"], cantidad, vence))
            self.vaciar(); self.refrescar()
            aviso(self.mensaje, f"Registrado: {v['nombre']} · Lote {v['lote']} · {cantidad} unidades. "
                                "Ya aparece en Historial y Movimiento.")
        except Exception as error:
            texto = str(error)
            if "Duplicate" in texto:
                texto = "Ese número de lote ya existe para este insumo."
            aviso(self.mensaje, texto, ok=False)