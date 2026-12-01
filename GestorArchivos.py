import os
import shutil
from tkinter import messagebox

class GestorArchivos:
    def __init__(self, config):
        self.directorio_base = ""
        self.config = config

    def establecer_directorio(self, ruta):
        self.directorio_base = ruta

    def obtener_canciones(self):
        if not self.directorio_base: return []

        # Leemos las extensiones del JSON
        exts = tuple(self.config.get("extensiones_validas"))

        archivos = []
        try:
            for f in os.listdir(self.directorio_base):
                if f.lower().endswith(exts):
                    archivos.append(f)
        except OSError:
            pass
        return archivos

    def mover_archivo(self, nombre_archivo, tipo_destino):
        if not self.directorio_base: return False

        # Leemos los nombres de carpeta del JSON
        nombres = self.config.get("nombres_carpetas")
        nombre_carpeta = nombres["guardar"] if tipo_destino == "guardar" else nombres["descartar"]

        ruta_carpeta_destino = os.path.join(self.directorio_base, nombre_carpeta)
        if not os.path.exists(ruta_carpeta_destino):
            os.makedirs(ruta_carpeta_destino)

        origen = os.path.join(self.directorio_base, nombre_archivo)
        destino = os.path.join(ruta_carpeta_destino, nombre_archivo)

        try:
            shutil.move(origen, destino)
            return True
        except Exception as e:
            messagebox.showerror("Error de Archivo", f"No se pudo mover el archivo:\n{e}")
            return False

    def mover_archivo_seguro(self, nombre_archivo, ruta_destino_deseada, nuevo_nombre=None):
        """
        Intenta mover el archivo a la ruta deseada.
        Si falla, intenta moverlo a la ruta por defecto (Fallback).
        Devuelve: (True/False, ruta_final_donde_quedo)
        """

        origen = os.path.join(self.directorio_base, nombre_archivo)

        if nuevo_nombre:
            nombre_archivo_nuevo = nuevo_nombre
        else:
            nombre_archivo_nuevo = nombre_archivo

        destino_final = os.path.join(ruta_destino_deseada, nombre_archivo_nuevo)

        # 1. Verificar si existe la carpeta destino, si no, crearla
        if not os.path.exists(ruta_destino_deseada):
            try:
                os.makedirs(ruta_destino_deseada)
            except OSError as e:
                print(f"Error creando carpeta destino {ruta_destino_deseada}: {e}")
                # Si no podemos crear la carpeta, forzamos el fallback
                return self._intentar_fallback(nombre_archivo, origen)

        # 2. Intentar mover
        try:
            shutil.move(origen, destino_final)
            return True, destino_final
        except Exception as e:
            print(f"Error moviendo a {ruta_destino_deseada}: {e}")
            return self._intentar_fallback(nombre_archivo, origen)

    def _intentar_fallback(self, nombre_archivo, ruta_origen):
        """Intenta mover a la carpeta Default si la original falló."""
        ruta_default = self.config.get("carpeta_default")

        # Si no hay default configurada o es inválida, nos rendimos
        if not ruta_default:
            return False, None

        destino_fallback = os.path.join(ruta_default, nombre_archivo)

        try:
            if not os.path.exists(ruta_default):
                os.makedirs(ruta_default)

            print(f"Aplicando Fallback: Moviendo a {ruta_default}")
            shutil.move(ruta_origen, destino_fallback)
            return True, destino_fallback
        except Exception as e:
            print(f"Error crítico en fallback: {e}")
            return False, None

    def restaurar_archivo(self, ruta_actual, nombre_archivo):
        """Mueve un archivo desde su ubicación actual de vuelta a la raíz."""
        ruta_destino = os.path.join(self.directorio_base, nombre_archivo)
        try:
            shutil.move(ruta_actual, ruta_destino)
            return True
        except Exception as e:
            print(f"Error al restaurar: {e}")
            return False
