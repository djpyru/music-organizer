import tkinter as tk
from tkinter import filedialog
import os


class VentanaDestino(tk.Toplevel):
    def __init__(self, parent, config):
        super().__init__(parent)
        self.config = config
        self.seleccion = None  # Aquí guardaremos la ruta elegida

        self.title("¿Dónde guardar?")
        self.geometry("400x500")

        # Hacemos que sea modal (bloquea la ventana principal)
        self.transient(parent)
        self.grab_set()

        self._crear_botones()

        # Centrar ventana
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry('{}x{}+{}+{}'.format(width, height, x, y))

    def _crear_botones(self):
        tk.Label(self, text="Selecciona destino", font=("Arial", 14, "bold")).pack(pady=10)

        # 1. Carpeta por defecto
        ruta_def = self.config.get("carpeta_default")
        nombre_def = os.path.basename(ruta_def) if ruta_def else "Defecto"
        self._btn(f"⭐ Por Defecto ({nombre_def})", ruta_def, "#90ee90")

        tk.Frame(self, height=2, bg="#ccc").pack(fill=tk.X, pady=10)

        # 2. Atajos
        atajos = self.config.get("atajos")
        for ruta in atajos:
            nombre = os.path.basename(ruta)
            self._btn(f"📂 {nombre}", ruta, "#e0e0e0")

        tk.Frame(self, height=2, bg="#ccc").pack(fill=tk.X, pady=10)

        # 3. Elegir otra
        self._btn("🔍 ELEGIR OTRA...", "manual", "#add8e6")

        # Botón Cancelar
        tk.Button(self, text="Cancelar", command=self.destroy, fg="red").pack(side=tk.BOTTOM, pady=10)

    def _btn(self, texto, valor, color):
        tk.Button(self, text=texto, bg=color, font=("Arial", 11),
                  command=lambda: self._finalizar(valor)).pack(fill=tk.X, padx=20, pady=3)

    def _finalizar(self, valor):
        if valor == "manual":
            ruta = filedialog.askdirectory()
            if ruta:
                self.seleccion = ruta
                self.destroy()
        else:
            self.seleccion = valor
            self.destroy()