from datetime import date
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator

AZUL, AMARILLO, VERDE, NARANJA, ROJO, TEXTO, GRIS = "#0B3D91", "#FFA600", "#1E9E4A", "#E07B00", "#C62828", "#142139", "#596579"


# ---------- cálculos ----------
def coma(x): return f"{x:.1f}".replace(".", ",")
def pct(v, t): return v / t * 100 if t else 0
def promedio(d): return sum(d) / len(d)
def mediana(d):
    o = sorted(d); m = len(o) // 2
    return o[m] if len(o) % 2 else (o[m - 1] + o[m]) / 2
def desviacion(d):
    if len(d) < 2: return 0
    m = promedio(d); return (sum((x - m) ** 2 for x in d) / (len(d) - 1)) ** 0.5
def calcular_edad(n):
    h = date.today(); return h.year - n.year - ((h.month, h.day) < (n.month, n.day))


# ---------- dibujo ----------
def ejes(fig, titulo, rejilla="y"):
    ax = fig.add_subplot(111)
    for lado in ax.spines.values(): lado.set_visible(False)
    ax.tick_params(length=0, colors=GRIS, labelsize=9); ax.set_axisbelow(True)
    ax.grid(axis=rejilla, color="#E3E8EF")
    ax.set_title(titulo, loc="left", fontsize=11, fontweight="bold", color=TEXTO, pad=10)
    return ax

def vacio(fig):
    fig.text(.5, .5, "Sin datos todavía", ha="center", color=GRIS, fontsize=12)
    return "Sin datos todavía", None

def horizontal(fig, nombres, valores, titulo, unidad=""):
    ax = ejes(fig, titulo, "x"); ys = list(range(len(valores)))[::-1]; t = sum(valores)
    ax.barh(ys, valores, color=[AMARILLO] + [AZUL] * (len(valores) - 1), height=.6)
    for y, v in zip(ys, valores):
        ax.text(v + max(valores) * .015, y, f"{v}{unidad} ({pct(v, t):.0f}%)", va="center", fontsize=9, color=TEXTO)
    ax.set_yticks(ys); ax.set_yticklabels([n[:28] for n in nombres], color=TEXTO)
    ax.set_xlim(0, max(valores) * 1.3)

def columnas(fig, titulo, etiquetas, series, linea=False):
    """series = [(nombre, valores, color)]; varias series -> barras agrupadas."""
    ax = ejes(fig, titulo); k = len(series); ancho = .7 / k
    for j, (nombre, vals, color) in enumerate(series):
        xs = [i + (j - (k - 1) / 2) * ancho for i in range(len(etiquetas))]
        if linea: ax.plot(xs, vals, color=color, marker="o", linewidth=2, label=nombre)
        else: ax.bar(xs, vals, width=ancho * .95, color=color, label=nombre)
        for x, v in zip(xs, vals):
            if v: ax.text(x, v + max(max(s[1]) for s in series) * .03, v, ha="center", fontsize=8, color=TEXTO)
    ax.set_xticks(range(len(etiquetas))); ax.set_xticklabels(etiquetas, color=TEXTO)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_ylim(0, max(max(s[1]) for s in series) * 1.3)
    if k > 1: ax.legend(frameon=False, fontsize=9, loc="upper left", ncol=k)

def anillo(fig, titulo, nombres, valores, colores, unidad):
    ax = fig.add_subplot(111); t = sum(valores)
    ax.pie(valores, colors=colores, startangle=90, counterclock=False, wedgeprops=dict(width=.38, edgecolor="white", linewidth=2))
    ax.text(0, .06, t, ha="center", va="center", fontsize=22, fontweight="bold", color=TEXTO)
    ax.text(0, -.2, unidad, ha="center", va="center", fontsize=9, color=GRIS)
    ax.set_title(titulo, loc="left", fontsize=11, fontweight="bold", color=TEXTO)
    ax.legend([Patch(color=c) for c in colores], [f"{n}: {v} ({pct(v, t):.0f}%)" for n, v in zip(nombres, valores)],
              frameon=False, fontsize=10, loc="center left", bbox_to_anchor=(1, .5))


# ---------- las 9 gráficas: cada una devuelve (interpretación, valores para el resumen) ----------
def edades(fig, filas):
    ed = [calcular_edad(f[0]) for f in filas]
    if not ed: return vacio(fig)
    grupos = [("60–69", 60, 69), ("70–79", 70, 79), ("80–89", 80, 89), ("90 o más", 90, 200)]
    cu = [sum(a <= e <= b for e in ed) for _, a, b in grupos]; k = cu.index(max(cu))
    columnas(fig, "Residentes activos por grupo de edad (años)", [g[0] for g in grupos], [("Residentes", cu, AZUL)])
    return f"El grupo más numeroso es el de {grupos[k][0]} años: {cu[k]} de {sum(cu)} residentes ({pct(cu[k], sum(cu)):.0f}%).", None

def sexo(fig, filas):
    if not filas: return vacio(fig)
    n, v = [str(f[0]) for f in filas], [int(f[1]) for f in filas]; k = v.index(max(v))
    anillo(fig, "Residentes activos por sexo", n, v, [AMARILLO if x == "Femenino" else AZUL for x in n], "residentes")
    return f"Predomina el sexo {n[k].lower()}: {v[k]} de {sum(v)} residentes ({pct(v[k], sum(v)):.0f}%).", v

def ingresos(fig, filas):
    if not filas: return vacio(fig)
    d = {int(a): int(n) for a, n in filas}; anios = list(range(min(d), max(d) + 1)); v = [d.get(a, 0) for a in anios]
    columnas(fig, "Ingresos de residentes por año", anios, [("Ingresos", v, AZUL)], linea=True)
    return f"El año con más ingresos fue {anios[v.index(max(v))]} ({max(v)}). En total hay {sum(v)} ingresos registrados.", v

def patologias(fig, filas):
    if not filas: return vacio(fig)
    n, v = [str(f[0]) for f in filas], [int(f[1]) for f in filas]
    horizontal(fig, n, v, "Patologías más registradas en los historiales")
    return f"La patología más frecuente es «{n[0]}» con {v[0]} registros ({pct(v[0], sum(v)):.0f}% de las mostradas).", v

def recetas(fig, filas):
    if not filas: return vacio(fig)
    n, v = [str(f[0]) for f in filas], [int(f[1]) for f in filas]
    horizontal(fig, n, v, "Medicamentos más recetados", " recetas")
    return f"El más recetado es {n[0]} ({v[0]} prescripciones): conviene mantener su stock sobre el mínimo.", v

def stock(fig, filas):
    if not filas: return vacio(fig)
    f = sorted(((str(n), int(d), int(m)) for n, d, m in filas), key=lambda x: x[1] / x[2] if x[2] else 9999)[:8]
    ax = ejes(fig, "Stock disponible frente al mínimo (los 8 insumos más justos)", "x"); ys = list(range(len(f)))[::-1]
    ax.barh(ys, [x[1] for x in f], color=[ROJO if d < m else AZUL for _, d, m in f], height=.6)
    tope = max(max(x[1], x[2]) for x in f) or 1
    for y, (_, d, m) in zip(ys, f):
        ax.plot([m, m], [y - .42, y + .42], color=TEXTO, linewidth=2)
        ax.text(max(d, m) + tope * .02, y, f"{d} (mín. {m})", va="center", fontsize=9, color=TEXTO)
    ax.set_yticks(ys); ax.set_yticklabels([x[0][:26] for x in f], color=TEXTO); ax.set_xlim(0, tope * 1.3)
    ax.legend([Patch(color=AZUL), Patch(color=ROJO), Line2D([0], [0], color=TEXTO, linewidth=2)],
              ["Stock suficiente", "Bajo el mínimo", "Stock mínimo"], frameon=False, fontsize=8, loc="upper right")
    bajos = [n for n, d, m in f if d < m]
    return (f"{len(bajos)} insumo(s) bajo el mínimo, hay que reponer: {', '.join(b[:24] for b in bajos[:3])}." if bajos
            else "Ningún insumo está bajo el mínimo."), [x[1] for x in f]

def vencimientos(fig, filas):
    d = {str(e): int(n) for e, n in filas}; n = [e for e in ("Vigente", "Próximo", "Vencido") if d.get(e)]
    if not n: return vacio(fig)
    col = {"Vigente": VERDE, "Próximo": NARANJA, "Vencido": ROJO}
    anillo(fig, "Estado de los lotes con unidades", n, [d[e] for e in n], [col[e] for e in n], "lotes")
    return (f"{d.get('Vigente', 0)} lotes vigentes, {d.get('Próximo', 0)} vencen en menos de 30 días "
            f"y {d.get('Vencido', 0)} ya vencieron (deben retirarse)."), [d[e] for e in n]

def movimientos(fig, filas):
    if not filas: return vacio(fig)
    meses = sorted({str(f[0]) for f in filas})[-6:]
    e = [sum(int(c) for m, t, c in filas if str(m) == x and t == "entrada") for x in meses]
    s = [sum(int(c) for m, t, c in filas if str(m) == x and t == "salida") for x in meses]
    columnas(fig, "Unidades que entran y salen del inventario por mes", [f"{m[5:]}/{m[:4]}" for m in meses],
             [("Entradas (compras)", e, AZUL), ("Salidas (a residentes)", s, AMARILLO)])
    return (f"En los {len(meses)} meses mostrados entraron {sum(e)} unidades y salieron {sum(s)}. "
            + ("El stock crece." if sum(e) > sum(s) else "Se consume más de lo que entra: conviene reponer.")), e + s

def proveedores(fig, filas):
    if not filas: return vacio(fig)
    n, v = [str(f[0]) for f in filas], [int(f[1]) for f in filas]
    horizontal(fig, n, v, "Unidades en stock según proveedor", " u.")
    return f"{n[0]} concentra el {pct(v[0], sum(v)):.0f}% de las unidades en stock.", v


GRAFICAS = {  # menú: (consulta SQL, función, qué muestra)
    "Residentes por grupo de edad": ("SELECT fecha_nac FROM Residente WHERE fecha_baja IS NULL", edades,
        "Cuántos residentes activos hay en cada década de vida."),
    "Residentes por sexo": ("SELECT sexo, COUNT(*) FROM Residente WHERE fecha_baja IS NULL GROUP BY sexo", sexo,
        "Proporción de mujeres y hombres entre los residentes activos."),
    "Ingresos de residentes por año": ("SELECT YEAR(fecha_ingreso), COUNT(*) FROM Residente "
        "GROUP BY YEAR(fecha_ingreso) ORDER BY YEAR(fecha_ingreso)", ingresos, "Cuántos residentes ingresaron cada año."),
    "Patologías más frecuentes": ("SELECT patologia, COUNT(*) FROM Historial GROUP BY patologia "
        "ORDER BY COUNT(*) DESC, patologia LIMIT 6", patologias, "Las enfermedades que más aparecen en los historiales."),
    "Medicamentos más recetados": ("SELECT i.nombre, COUNT(*) FROM Prescripcion p "
        "JOIN Medicamento m ON m.id_medicamento = p.id_medicamento JOIN Insumo i ON i.id_insumo = m.id_insumo "
        "GROUP BY i.id_insumo, i.nombre ORDER BY COUNT(*) DESC, i.nombre LIMIT 6", recetas,
        "Qué medicamentos tienen más prescripciones."),
    "Stock disponible vs. mínimo": ("SELECT nombre, stock_disponible, stock_min FROM v_stock", stock,
        "Cuánto hay de cada insumo comparado con el mínimo que debería haber."),
    "Estado de vencimiento de lotes": ("SELECT estado, COUNT(*) FROM v_vencimientos WHERE cantidad > 0 GROUP BY estado",
        vencimientos, "Lotes vigentes, próximos a vencer (30 días) o ya vencidos."),
    "Entradas y salidas por mes": ("SELECT CONCAT(YEAR(fecha), '-', LPAD(MONTH(fecha), 2, '0')) AS mes, tipo, SUM(cantidad) "
        "FROM Movimiento GROUP BY mes, tipo ORDER BY mes", movimientos,
        "Unidades compradas (entradas) y entregadas a residentes (salidas) cada mes."),
    "Stock por proveedor": ("SELECT p.nombre, SUM(l.cantidad) FROM Lote l JOIN Proveedor p ON p.id_proveedor = l.id_proveedor "
        "GROUP BY p.id_proveedor, p.nombre HAVING SUM(l.cantidad) > 0 ORDER BY SUM(l.cantidad) DESC", proveedores,
        "Cuántas unidades en stock vienen de cada proveedor."),
}