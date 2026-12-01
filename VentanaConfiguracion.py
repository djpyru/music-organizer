import tkinter as tk
from tkinter import filedialog, messagebox


class VentanaConfiguracion(tk.Toplevel):
    def __init__(self, parent, config):
        super().__init__(parent)
        self.config = config
        self.title("Configuración de Carpetas")
        self.geometry("600x500")

        # Variables
        self.var_origen = tk.StringVar(value=config.get("carpeta_origen"))
        self.var_descarte = tk.StringVar(value=config.get("carpeta_descartados"))
        self.var_default = tk.StringVar(value=config.get("carpeta_default"))

        self._crear_ui()

    def _crear_ui(self):
        pad_opts = {'padx': 10, 'pady': 5}

        # 1. Origen
        self._crear_selector_carpeta("📂 Carpeta Origen (Música a organizar):", self.var_origen)

        # 2. Descartes
        self._crear_selector_carpeta("🗑️ Carpeta Descartes (Tecla D):", self.var_descarte)

        # 3. Default Guardar
        self._crear_selector_carpeta("✅ Carpeta Guardado por Defecto (Tecla A):", self.var_default)

        tk.Frame(self, height=2, bg="black").pack(fill=tk.X, pady=10)

        # 4. Atajos Rápidos
        tk.Label(self, text="⚡ Atajos Rápidos (Aparecerán al guardar):", font=("Arial", 10, "bold")).pack(**pad_opts)

        frame_atajos = tk.Frame(self)
        frame_atajos.pack(fill=tk.BOTH, expand=True, padx=10)

        self.lista_atajos = tk.Listbox(frame_atajos)
        self.lista_atajos.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Cargar atajos existentes
        for atajo in self.config.get("atajos"):
            self.lista_atajos.insert(tk.END, atajo)

        # Botones Atajos
        frame_btns = tk.Frame(frame_atajos)
        frame_btns.pack(side=tk.RIGHT, fill=tk.Y)
        tk.Button(frame_btns, text="➕ Añadir", command=self._anadir_atajo).pack(pady=5)
        tk.Button(frame_btns, text="➖ Quitar", command=self._quitar_atajo).pack(pady=5)

        # Botón Guardar Todo
        tk.Button(self, text="💾 GUARDAR CONFIGURACIÓN", bg="#90ee90", font=("Arial", 12, "bold"),
                  command=self._guardar_todo).pack(pady=20, fill=tk.X, padx=20)

    def _crear_selector_carpeta(self, texto, variable):
        frame = tk.Frame(self)
        frame.pack(fill=tk.X, padx=10, pady=5)
        tk.Label(frame, text=texto, font=("Arial", 9, "bold")).pack(anchor="w")

        subframe = tk.Frame(frame)
        subframe.pack(fill=tk.X)
        tk.Entry(subframe, textvariable=variable).pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Button(subframe, text="...", width=3,
                  command=lambda: variable.set(filedialog.askdirectory())).pack(side=tk.RIGHT)

    def _anadir_atajo(self):
        ruta = filedialog.askdirectory()
        if ruta:
            # Evitar duplicados
            if ruta not in self.lista_atajos.get(0, tk.END):
                self.lista_atajos.insert(tk.END, ruta)

    def _quitar_atajo(self):
        seleccion = self.lista_atajos.curselection()
        if seleccion:
            self.lista_atajos.delete(seleccion[0])

    def _guardar_todo(self):
        self.config.set("carpeta_origen", self.var_origen.get())
        self.config.set("carpeta_descartados", self.var_descarte.get())
        self.config.set("carpeta_default", self.var_default.get())

        # Guardar lista de atajos
        atajos = list(self.lista_atajos.get(0, tk.END))
        self.config.set("atajos", atajos)

        self.config.guardar()
        messagebox.showinfo("Éxito", "Configuración guardada.\nReinicia la carga de canciones si cambiaste el origen.")
        self.destroy()