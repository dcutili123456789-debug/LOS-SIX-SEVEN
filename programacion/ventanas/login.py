from ventanas.estilo import *
import tkinter as tk
from db import autenticar


class Login(tk.Frame):
    def __init__(self, padre, al_entrar):
        super().__init__(padre,bg=AZUL)
        self.al_entrar=al_entrar
        etiqueta(self,'La Estancia',bg=AZUL,fg=AMARILLO,font=(FUENTE,32,'bold')).pack(pady=(0,12))
        etiqueta(self,'Casa de asistencia al adulto mayor',bg=AZUL,fg=BLANCO,font=(FUENTE,14)).pack(pady=(0,22))
        card=tk.Frame(self,bg=BLANCO,padx=26,pady=22,highlightthickness=1,highlightbackground=BORDE); card.pack()
        etiqueta(card,'Iniciar sesión',fg=TEXTO,font=(FUENTE,21,'bold')).pack(anchor='w',pady=(0,12))
        etiqueta(card,'Usuario').pack(anchor='w')
        self.usuario=entrada(card,width=30); self.usuario.pack(fill='x',ipady=10,pady=(5,14))
        etiqueta(card,'Contraseña').pack(anchor='w')
        self.clave=entrada(card,width=30,show='*'); self.clave.pack(fill='x',ipady=10,pady=(5,10))
        self.error=etiqueta(card,'',fg=ROJO,font=(FUENTE,11,'bold'),wraplength=300,justify='left')
        self.error.pack(anchor='w',pady=(0,12))
        boton(card,'Ingresar',self.ingresar,amarillo=True).pack(fill='x')
        self.clave.bind('<Return>',lambda e:self.ingresar()); self.usuario.focus_set()

    def ingresar(self):
        nombre=self.usuario.get().strip()
        try:
            r = autenticar(nombre, self.clave.get())
        except Exception as error:
            self.error.config(text=str(error))
            return
        if r:
            self.al_entrar(nombre)
        else:
            self.error.config(text="Usuario o contraseña incorrectos")