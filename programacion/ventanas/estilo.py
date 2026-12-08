import tkinter as tk
from tkinter import ttk
from datetime import date
AZUL='#0B3D91'; AMARILLO='#FFA600'; FONDO='#F0F4F9'; BLANCO='#FFFFFF'; TEXTO='#142139'; GRIS='#596579'; BORDE='#A0AEC2'
ROJO='#C62828'; VERDE='#1E7B34'; NARANJA='#B45309'; AZUL_CLARO='#DCE9FA'; GRIS_CAMPO='#EEF2F7'
FUENTE='Segoe UI'
def configurar(root):
    root.option_add('*Font', (FUENTE, 11))
    s=ttk.Style(root); s.theme_use('clam')
    s.configure('TCombobox', padding=8, fieldbackground=BLANCO, background=BLANCO, foreground=TEXTO, bordercolor=BORDE, arrowsize=15)
    s.map('TCombobox', fieldbackground=[('readonly',BLANCO)], foreground=[('readonly',TEXTO)], selectbackground=[('readonly',BLANCO)], selectforeground=[('readonly',TEXTO)])
    s.configure('Treeview', background=BLANCO, fieldbackground=BLANCO, foreground=TEXTO, rowheight=34, font=(FUENTE,10))
    s.configure('Treeview.Heading', background=AZUL, foreground=BLANCO, font=(FUENTE,10,'bold'), padding=9)
    s.map('Treeview.Heading', background=[('active','#174FA6')]); s.map('Treeview',background=[('selected',AZUL_CLARO)],foreground=[('selected',TEXTO)])
def etiqueta(p,text,**kw):
    return tk.Label(p,text=text,bg=kw.pop('bg',BLANCO),fg=kw.pop('fg',GRIS),font=kw.pop('font',(FUENTE,11)),**kw)
def entrada(p,**kw):
    return tk.Entry(p,bg=BLANCO,fg=TEXTO,insertbackground=TEXTO,relief='flat',highlightthickness=1,highlightbackground=BORDE,highlightcolor=AZUL,font=(FUENTE,12),**kw)
def boton(p,text,command,sec=False,amarillo=False):
    bg=AMARILLO if amarillo else BLANCO if sec else AZUL; fg=AZUL if sec or amarillo else BLANCO
    b=tk.Button(p,text=text,command=command,bg=bg,fg=fg,activebackground='#FFD071' if amarillo else AZUL_CLARO if sec else '#174FA6',activeforeground=fg,relief='flat',bd=0,highlightthickness=1 if sec else 0,highlightbackground=AZUL,font=(FUENTE,11,'bold'),cursor='hand2',padx=25,pady=12)
    return b
def pagina(p,titulo):
    p.configure(bg=FONDO,padx=30,pady=22)
    p.lbl_titulo=etiqueta(p,titulo,bg=FONDO,fg=TEXTO,font=(FUENTE,25,'bold')); p.lbl_titulo.pack(fill='x')
    tk.Frame(p,bg=AMARILLO,width=64,height=5).pack(anchor='w',pady=(8,16))
    card=tk.Frame(p,bg=BLANCO,highlightthickness=1,highlightbackground='#D3DAE4',padx=20,pady=14)
    card.pack(fill='both',expand=True); return card
def campos(p,items,opciones=None,completos=(),obligatorios=(),editables=()):
    opciones=opciones or {}; widgets={}; r=c=0
    for i in range(2): p.columnconfigure(i,weight=1,uniform='campos')
    for clave,texto in items:
        full=clave in completos
        if full and c: r+=2; c=0
        span=2 if full else 1
        titulo=tk.Frame(p,bg=BLANCO); titulo.grid(row=r,column=c,columnspan=span,sticky='w',padx=9,pady=(8,3))
        lbl=etiqueta(titulo,texto); lbl.pack(side='left')
        if clave in obligatorios: etiqueta(titulo,' *',fg=ROJO).pack(side='left')
        if clave in opciones:
            e=ttk.Combobox(p,values=opciones[clave],state='normal' if clave in editables else 'readonly',width=1)
        else:
            e=entrada(p,width=1)
        e.grid(row=r+1,column=c,columnspan=span,sticky='ew',padx=9,ipady=6 if clave not in opciones else 0)
        e.etiqueta=lbl; e.texto_base=texto
        widgets[clave]=e
        if full or c: r+=2;c=0
        else: c=1
    return widgets
def limpiar_campos(widgets):
    for e in widgets.values():
        if isinstance(e,ttk.Combobox): e.set('')
        else:
            previo=str(e.cget('state')); e.config(state='normal'); e.delete(0,'end'); e.config(state=previo)
def fijar(e,texto):
    # escribe en un campo de solo lectura
    e.config(state='normal'); e.delete(0,'end'); e.insert(0,texto); e.config(state='readonly',readonlybackground=GRIS_CAMPO)
def hoy_texto():
    return date.today().strftime('%d/%m/%Y')
def nota(p,texto):
    return etiqueta(p,texto,fg=GRIS,font=(FUENTE,10,'italic'),justify='left',anchor='w')
def aviso(lbl,texto,ok=True):
    lbl.config(text=('✔ ' if ok else '✖ ')+texto,bg='#E6F4EA' if ok else '#FDECEA',fg=VERDE if ok else ROJO)
def aviso_borrar(lbl):
    lbl.config(text='',bg=BLANCO)
_COLORES={'Vigente':'verde','Suficiente':'verde','Próximo':'naranja','Vencido':'rojo','Bajo mínimo':'rojo'}
def colorear(estado):
    tag=_COLORES.get(estado)
    return ('● '+estado,(tag,)) if tag else (estado,())
def configurar_tags(tabla):
    tabla.tag_configure('verde',foreground='#1E9E4A'); tabla.tag_configure('naranja',foreground='#E07B00'); tabla.tag_configure('rojo',foreground=ROJO)
def acciones(p,registrar,consultar,limpiar=None):
    f=tk.Frame(p,bg=BLANCO); f.pack(fill='x',pady=(16,0))
    boton(f,'Registrar',registrar).pack(side='left',padx=(9,12))
    if limpiar: boton(f,'Limpiar',limpiar,sec=True).pack(side='left',padx=(0,12))
    boton(f,'Consultar',consultar,sec=True).pack(side='left')
    msg=tk.Label(f,text='',bg=BLANCO,font=(FUENTE,11,'bold'),anchor='w',padx=12,pady=12)
    msg.pack(side='left',fill='x',expand=True,padx=(12,0)); return msg
def formulario(p,titulo,items,registrar,destino,opciones=None,completos=(),obligatorios=(),al_limpiar=None):
    card=pagina(p,titulo); p.card=card
    f=tk.Frame(card,bg=BLANCO); f.pack(fill='x'); w=campos(f,items,opciones,completos,obligatorios)
    todos=dict(w)
    def limpiar():
        limpiar_campos(todos); aviso_borrar(p.mensaje)
        if al_limpiar: al_limpiar()
    p.mensaje=acciones(card,registrar,lambda:p.winfo_toplevel().abrir_consulta(destino),limpiar)
    return w