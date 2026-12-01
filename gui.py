import tkinter as tk
from tkinter import filedialog, messagebox
import os
import pygame
from pathlib import Path

# Tus módulos
import Reproductor
import GestorArchivos
import Configuracion
import GestorMetadatos
import VentanaDestino
import VentanaConfiguracion


class AplicacionGUI(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Organizador Dj Pyru - Pro Edition")
        self.geometry("1000x600")  # <--- MÁS ANCHO PARA EL PANEL DERECHO

        self.cfg = Configuracion.Configuracion()
        self.audio = Reproductor.ReproductorAudio()
        self.gestor = GestorArchivos.GestorArchivos(self.cfg)
        self.meta_editor = GestorMetadatos.GestorMetadatos()

        self.cancion_actual = None

        # Variables Control Slider
        self.ignorando_slider = False
        self.duracion_cancion = 0
        self.var_tiempo = tk.DoubleVar(value=0)
        self.en_arrastre = False
        self.offset_tiempo = 0

        # Variables Metadatos (Binding)
        self.var_titulo = tk.StringVar()
        self.var_artista = tk.StringVar()
        self.var_anio = tk.StringVar()
        self.var_comentario = tk.StringVar()

        self.historial = []

        # --- MENÚ SUPERIOR (Configuración) ---
        menubar = tk.Menu(self)
        self.config(menu=menubar)
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Opciones", menu=file_menu)
        file_menu.add_command(label="⚙️ Configuración", command=self._abrir_configuracion)
        file_menu.add_separator()
        file_menu.add_command(label="Salir", command=self._al_cerrar)

        # --- DISEÑO DE PANELES ---
        # Contenedor principal para dividir Izquierda/Derecha
        main_container = tk.Frame(self)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # --- INTERFAZ (Paneles) ---
        self._construir_paneles()
        self._configurar_teclado()

        # Cargar lista inicial
        self._recargar_desde_origen()

        self.protocol("WM_DELETE_WINDOW", self._al_cerrar)
        self.after(500, self._actualizar_ui_periodico)

    def _construir_paneles(self):
        # (Aquí va tu código de _inicializar_panel_izquierdo y derecho)
        # Puedes copiar el que tenías, es idéntico visualmente,
        # salvo que quitamos el botón de "Seleccionar Carpeta" del panel izquierdo
        # porque ahora se hace desde el menú Configuración.

        main_container = tk.Frame(self)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.panel_izq = tk.Frame(main_container)
        self.panel_izq.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tk.Frame(main_container, width=2, bg="#ccc").pack(side=tk.LEFT, fill=tk.Y, padx=10)
        self.panel_der = tk.Frame(main_container, width=350)
        self.panel_der.pack(side=tk.RIGHT, fill=tk.Y)

        self._inicializar_panel_izquierdo()
        self._inicializar_panel_derecho()

    def _configurar_teclado(self):
        # 1. PLAY / PAUSA (Espacio)
        def manejo_espacio(event):
            if not self._esta_escribiendo():
                self._accion_playpausa()
                # 'break' evita que el espacio haga scroll en la lista si está seleccionada
                return "break"

                # 2. GUARDAR / DESCARTAR (A y D)

        def manejo_teclas(event, accion):
            # Si NO estamos escribiendo, ejecutamos la acción
            if not self._esta_escribiendo():
                if accion == "guardar": self._flujo_guardar()  # <--- CAMBIO
                if accion == "descartar": self._flujo_descartar()  # <--- CAMBIO

        # 3. DESHACER (Ctrl + Z)
        def manejo_deshacer(event):
            # El Ctrl+Z dentro de un Entry ya hace "deshacer texto" nativamente.
            # Solo queremos deshacer MOVER ARCHIVO si NO estamos escribiendo.
            if not self._esta_escribiendo():
                self._deshacer_accion()

        # --- ASIGNACIÓN DE BINDINGS ---
        self.bind('<space>', manejo_espacio)
        self.bind('a', lambda e: manejo_teclas(e, "guardar"))
        self.bind('d', lambda e: manejo_teclas(e, "descartar"))

        # Atajos estándar
        self.bind('<Control-z>', manejo_deshacer)
        self.bind('<Command-z>', manejo_deshacer)  # Para Mac

    # ==========================================
    # PANEL IZQUIERDO (Reproductor y Lista)
    # ==========================================
    def _inicializar_panel_izquierdo(self):
        # Label informativo carpeta actual
        self.lbl_info = tk.Label(self.panel_izq, text="Carpeta: Sin configurar", fg="gray")
        self.lbl_info.pack(pady=5)

        # Reproductor
        frame_player = tk.Frame(self.panel_izq, bd=2, relief=tk.GROOVE, padx=10, pady=10)
        frame_player.pack(fill=tk.X, pady=10)
        self.lbl_cancion_titulo = tk.Label(frame_player, text="---", font=("Arial", 10, "bold"))
        self.lbl_cancion_titulo.pack()
        self.slider_progreso = tk.Scale(frame_player, variable=self.var_tiempo, orient=tk.HORIZONTAL, showvalue=0)
        self.slider_progreso.pack(fill=tk.X)
        self.slider_progreso.bind("<ButtonPress-1>", self._inicio_arrastre)
        self.slider_progreso.bind("<ButtonRelease-1>", self._fin_arrastre)
        self.btn_control = tk.Button(frame_player, text="⏸", command=self._accion_playpausa)
        self.btn_control.pack()

        # Lista
        self.lista_box = tk.Listbox(self.panel_izq)
        self.lista_box.pack(fill=tk.BOTH, expand=True)
        self.lista_box.bind('<<ListboxSelect>>', self._al_seleccionar_cancion)

        # Botones inferiores
        frame_btns = tk.Frame(self.panel_izq)
        frame_btns.pack(fill=tk.X, pady=10)
        tk.Button(frame_btns, text="✅ GUARDAR (A)", bg="#90ee90", command=self._flujo_guardar).pack(side=tk.LEFT,
                                                                                                    padx=5)
        tk.Button(frame_btns, text="🗑️ DESCARTAR (D)", bg="#ffcccb", command=self._flujo_descartar).pack(side=tk.RIGHT,
                                                                                                         padx=5)
    # ==========================================
    # PANEL DERECHO (Editor de Metadatos)
    # ==========================================
    def _inicializar_panel_derecho(self):
        self.panel_der.config(width=350)
        tk.Label(self.panel_der, text="✏️ EDITAR TAGS", font=("Arial", 12, "bold")).pack(pady=(0, 20))

        # Helper para crear campos rápido
        def crear_campo(label_text, variable):
            frame = tk.Frame(self.panel_der, pady=5)
            frame.pack(fill=tk.X, padx=10)  # padx=10 da margen a los lados

            tk.Label(frame, text=label_text, anchor="w", font=("Arial", 10, "bold")).pack(fill=tk.X)

            # width=40 hace el campo mucho más ancho por defecto
            # font=("Arial", 11) hace la letra un poco más grande y legible
            entry = tk.Entry(frame, textvariable=variable, width=40, font=("Arial", 11))
            entry.pack(fill=tk.X, ipady=3)  # ipady hace el campo más alto (más cómodo de clicar)

        crear_campo("Título:", self.var_titulo)
        crear_campo("Artista:", self.var_artista)
        crear_campo("Año:", self.var_anio)
        crear_campo("Comentarios:", self.var_comentario)

        tk.Button(self.panel_der, text="💾 Guardar Tags", bg="#ddd",
                  command=self._guardar_metadatos_cancion).pack(pady=20, fill=tk.X)

        # La creamos etiqueta vacía (text="") y la guardamos en self para usarla luego
        self.lbl_estado = tk.Label(self.panel_der, text="", font=("Arial", 9, "bold"), fg="green")
        self.lbl_estado.pack(pady=5)

    # ==========================================
    # LÓGICA
    # ==========================================

    def _recargar_desde_origen(self):
        origen = self.cfg.get("carpeta_origen")
        if origen and os.path.exists(origen):
            self.lbl_info.config(text=f"Origen: {origen}")
            self.gestor.directorio_base = origen  # Actualizamos gestor

            self.lista_box.delete(0, tk.END)
            canciones = self.gestor.obtener_canciones()  # El gestor debe usar os.listdir(origen)
            for c in canciones: self.lista_box.insert(tk.END, c)
        else:
            self.lbl_info.config(text="⚠️ Configura la carpeta de origen en Opciones")

    def _abrir_configuracion(self):
        ventana = VentanaConfiguracion.VentanaConfiguracion(self, self.cfg)
        self.wait_window(ventana)  # Esperamos a que cierre
        self._recargar_desde_origen()  # Recargamos por si cambió el origen

    # --- FLUJO DE GUARDADO (Tecla A) ---
    def _flujo_guardar(self):
        if not self.cancion_actual: return

        # 1. Abrir ventana de selección (Bloqueante)
        popup = VentanaDestino.VentanaDestino(self, self.cfg)
        self.wait_window(popup)  # El código se pausa aquí hasta que se cierre el popup

        ruta_destino = popup.seleccion

        # 2. Si el usuario canceló (cerró la ventana sin elegir), no hacemos nada
        if not ruta_destino:
            return

        # 3. Proceder a mover
        self._ejecutar_movimiento(ruta_destino, "guardado")

    # --- FLUJO DE DESCARTE (Tecla D) ---
    def _flujo_descartar(self):
        if not self.cancion_actual: return

        destino = self.cfg.get("carpeta_descartados")
        if not destino:
            messagebox.showerror("Error", "Configura la carpeta de Descartes primero.")
            return

        self._ejecutar_movimiento(destino, "descartado")

    # --- LÓGICA COMÚN DE MOVIMIENTO ---
    def _ejecutar_movimiento(self, carpeta_destino, tipo_accion):
        # 1. Validaciones básicas UI
        if not self.cancion_actual: return

        idx = self.lista_box.curselection()
        indice_visual = idx[0] if idx else 0
        nombre_archivo = self.cancion_actual

        # 2. Detener audio (Responsabilidad de la GUI)
        self.audio.detener()

        # Crear el nuevo nombre del archivo con el título editado, si estamos guardando
        if tipo_accion == "guardado":
            archivo = Path(nombre_archivo)
            extension = archivo.suffix
            nuevo_nombre = self.var_titulo.get() + extension
        else:
            nuevo_nombre = nombre_archivo

        # 3. Delegar el trabajo sucio al Gestor
        # El gestor nos devuelve si tuvo éxito y dónde acabó realmente el archivo
        exito, ruta_final = self.gestor.mover_archivo_seguro(nombre_archivo, carpeta_destino, nuevo_nombre)

        if exito:
            # Comprobar si hubo fallback (si la ruta final no es la que pedimos)
            ruta_esperada = os.path.join(carpeta_destino, nuevo_nombre)

            if ruta_final != ruta_esperada and tipo_accion == "guardado":
                messagebox.showinfo("Aviso",
                                    "Hubo un problema con la carpeta seleccionada.\nSe ha movido a la carpeta por Defecto.")

            # Guardar historial
            accion_info = {
                "nombre": nombre_archivo,
                "ruta_completa_actual": ruta_final,
                "indice": indice_visual
            }
            self.historial.append(accion_info)
            self._eliminar_actual_y_avanzar(indice_visual)
        else:
            # Si el gestor devuelve False, es que falló todo (incluso el fallback)
            messagebox.showerror("Error",
                                 "No se pudo mover el archivo (ni siquiera a la carpeta por defecto). Revisa permisos.")
            # Si falla, volvemos a cargar la canción para que el usuario no pierda el hilo
            ruta_origen = os.path.join(self.gestor.directorio_base, nombre_archivo)
            self.audio.reproducir(ruta_origen)

    # --- DESHACER (Actualizado para rutas absolutas) ---
    def _deshacer_accion(self):
        if not self.historial: return

        ultima = self.historial.pop()
        ruta_actual = ultima["ruta_completa_actual"]
        indice = ultima["indice"]
        nombre = ultima["nombre"]

        # Delegamos la restauración al gestor
        exito = self.gestor.restaurar_archivo(ruta_actual, nombre)

        if exito:
            self.lista_box.insert(indice, nombre)
            self.lista_box.selection_clear(0, tk.END)
            self.lista_box.selection_set(indice)
            self.lista_box.event_generate("<<ListboxSelect>>")
        else:
            messagebox.showerror("Error", f"No se pudo restaurar el archivo {nombre}")
    def _seleccionar_carpeta(self):
        ruta = filedialog.askdirectory()
        if ruta:
            self.gestor.directorio_base = ruta
            self.cfg.set("ultimo_directorio", ruta)
            self.lbl_info.config(text=ruta)
            self.historial.clear()
            self._cargar_lista()

    def _cargar_lista(self):
        self.lista_box.delete(0, tk.END)
        canciones = self.gestor.obtener_canciones()
        for c in canciones: self.lista_box.insert(tk.END, c)

    def _al_seleccionar_cancion(self, event):
        seleccion = self.lista_box.curselection()
        if not seleccion: return

        nombre_cancion = self.lista_box.get(seleccion[0])
        if self.cancion_actual == nombre_cancion: return

        self.cancion_actual = nombre_cancion
        ruta_completa = os.path.join(self.gestor.directorio_base, nombre_cancion)

        # 1. Actualizar Reproductor UI
        self.lbl_cancion_titulo.config(text=nombre_cancion)
        self.btn_control.config(text="⏸")
        self.offset_tiempo = 0
        self.var_tiempo.set(0)

        # 2. Cargar Duración
        try:
            sound = pygame.mixer.Sound(ruta_completa)
            self.duracion_cancion = sound.get_length()
        except:
            self.duracion_cancion = 100

        self.ignorando_slider = True
        self.slider_progreso.config(to=self.duracion_cancion)
        self.ignorando_slider = False

        # 3. Reproducir
        self.audio.reproducir(ruta_completa)

        # 4. CARGAR METADATOS EN EL PANEL DERECHO
        tags = self.meta_editor.obtener_tags(ruta_completa)
        self.var_titulo.set(tags.get("title", ""))
        self.var_artista.set(tags.get("artist", ""))
        self.var_anio.set(tags.get("date", ""))
        self.var_comentario.set(tags.get("comment", ""))

    def _guardar_metadatos_cancion(self):
        """Guarda los cambios de la derecha en el archivo MP3."""
        if not self.cancion_actual: return

        ruta_completa = os.path.join(self.gestor.directorio_base, self.cancion_actual)

        nuevos_datos = {
            "title": self.var_titulo.get(),
            "artist": self.var_artista.get(),
            "date": self.var_anio.get(),
            "comment": self.var_comentario.get()
        }

        # IMPORTANTE: Windows bloquea archivos en uso.
        # Debemos detener la música, guardar y volver a cargar.
        posicion_actual = pygame.mixer.music.get_pos() / 1000.0  # Guardamos posición
        self.audio.detener()  # Soltamos el archivo

        exito = self.meta_editor.guardar_tags(ruta_completa, nuevos_datos)

        if exito:
            # A. Reseteamos la barra visual a 0
            self.var_tiempo.set(0)

            # B. IMPORTANTE: Reseteamos el contador interno de desplazamiento
            # Si no haces esto, la barra podría saltar sola en el siguiente ciclo
            self.offset_tiempo = 0

            # C. Reproducimos desde el principio (sin saltar_a)
            self.audio.reproducir(ruta_completa)

            # 1. Ponemos el texto en verde
            self.lbl_estado.config(text="✅ ¡Guardado correctamente!", fg="green")

            # 2. Programamos que se borre solo dentro de 2000 ms (2 segundos)
            self.after(2000, lambda: self.lbl_estado.config(text=""))
        else:
            messagebox.showerror("Error", "No se pudieron guardar los tags. Verifica permisos.")
            self.lbl_estado.config(text="❌ Error al guardar", fg="red")
            self.after(3000, lambda: self.lbl_estado.config(text=""))

    def _accion_playpausa(self):
        if not self.cancion_actual: return
        pausado = self.audio.alternar_pausa()
        self.btn_control.config(text="▶" if pausado else "⏸")

    def _inicio_arrastre(self, event):
        self.en_arrastre = True

    def _fin_arrastre(self, event):
        if not self.cancion_actual: return
        segundo_destino = self.slider_progreso.get()
        self.offset_tiempo = segundo_destino
        self.audio.saltar_a(segundo_destino)
        self.en_arrastre = False

    def _actualizar_ui_periodico(self):
        if pygame.mixer.music.get_busy() and not self.en_arrastre:
            ms_reproducidos = pygame.mixer.music.get_pos()
            if ms_reproducidos != -1:
                segundos_reales = self.offset_tiempo + (ms_reproducidos / 1000.0)
                self.var_tiempo.set(segundos_reales)
        self.after(500, self._actualizar_ui_periodico)

    def _procesar_accion(self, accion):
        if not self.cancion_actual: return
        idx = self.lista_box.curselection()
        indice_visual = idx[0] if idx else 0
        nombre_archivo = self.cancion_actual
        nombres_carpetas = self.cfg.get("nombres_carpetas")
        carpeta_destino = nombres_carpetas["guardar"] if accion == "guardar" else nombres_carpetas["descartar"]
        ruta_futura = os.path.join(self.gestor.directorio_base, carpeta_destino, nombre_archivo)

        self.audio.detener()
        exito = self.gestor.mover_archivo(self.cancion_actual, accion)

        if exito:
            accion_info = {"nombre": nombre_archivo, "ruta_completa_actual": ruta_futura, "indice": indice_visual}
            self.historial.append(accion_info)
            self._eliminar_actual_y_avanzar(indice_visual)

    def _eliminar_actual_y_avanzar(self, indice_borrado):
        self.lista_box.delete(indice_borrado)
        self.cancion_actual = None
        self.lbl_cancion_titulo.config(text="---")
        self.var_tiempo.set(0)
        # Limpiar panel derecho también
        self.var_titulo.set("")
        self.var_artista.set("")
        self.var_anio.set("")
        self.var_comentario.set("")

        if self.lista_box.size() > 0:
            nuevo_idx = indice_borrado if indice_borrado < self.lista_box.size() else indice_borrado - 1
            if nuevo_idx >= 0:
                self.lista_box.selection_clear(0, tk.END)
                self.lista_box.selection_set(nuevo_idx)
                self.lista_box.event_generate("<<ListboxSelect>>")

    def _al_cerrar(self):
        self.cfg.guardar()
        self.audio.detener()
        self.destroy()

    def _esta_escribiendo(self):
        """Devuelve True si el usuario tiene el foco en un campo de texto (Entry)."""
        widget_foco = self.focus_get()
        # Si el widget seleccionado es una instancia de Entry (caja de texto)
        if isinstance(widget_foco, tk.Entry):
            return True
        return False

if __name__ == "__main__":
    app = AplicacionGUI()
    app.mainloop()