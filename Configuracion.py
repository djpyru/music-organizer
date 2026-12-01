import json
import os
import sys
from pathlib import Path

class Configuracion:
    def __init__(self, archivo="config_djpyru_app.json"):
        # Definimos el nombre de la carpeta donde se guardará todo
        self.nombre_app = "OrganizadorDjPyru"

        # Obtenemos la ruta ABSOLUTA y PERSISTENTE del sistema
        self.ruta_archivo = self._obtener_ruta_sistema(archivo)

        # Valores por defecto (si no existe el archivo)
        self.datos = {
            "carpeta_origen": "",  # Dónde buscar canciones
            "carpeta_descartados": "",  # Dónde van con "D"
            "carpeta_default": "",  # Dónde van con "A" (si falla o por defecto)
            "atajos": [],  # Lista de rutas: ["C:/Musica/Techno", "C:/Musica/House"]
            "extensiones_validas": [".mp3"]
        }
        self.cargar()

    def _obtener_ruta_sistema(self, nombre_archivo):
        """
        Devuelve la ruta completa donde guardar el archivo de configuración
        usando las carpetas estándar del sistema operativo para que no se borren.
        """
        home = Path.home()

        if sys.platform == "darwin":  # macOS
            # Ruta: /Users/Usuario/Library/Application Support/OrganizadorDjPyru/
            carpeta_base = home / "Library" / "Application Support" / self.nombre_app

        elif sys.platform == "win32":  # Windows
            # Ruta: C:\Users\Usuario\AppData\Roaming\OrganizadorDjPyru\
            carpeta_base = Path(os.getenv('APPDATA')) / self.nombre_app

        else:  # Linux y otros
            carpeta_base = home / ".config" / self.nombre_app

        # IMPORTANTE: Crear la carpeta si no existe
        try:
            carpeta_base.mkdir(parents=True, exist_ok=True)
        except PermissionError:
            print(f"Error: No se pudo crear la carpeta de configuración en {carpeta_base}")

        # Devolvemos la ruta completa incluyendo el nombre del archivo
        return carpeta_base / nombre_archivo

    def cargar(self):
        if os.path.exists(self.ruta_archivo):
            try:
                with open(self.ruta_archivo, 'r', encoding='utf-8') as f:
                    datos_cargados = json.load(f)
                    # Actualizamos el diccionario default con lo que leamos
                    # (así si añades nuevas opciones en el futuro, no rompe configs viejas)
                    self.datos.update(datos_cargados)
            except Exception as e:
                print(f"Error cargando config: {e}")

    def guardar(self):
        """Guarda la configuración actual en disco."""
        try:
            with open(self.ruta_archivo, 'w', encoding='utf-8') as f:
                json.dump(self.datos, f, indent=4)
        except Exception as e:
            print(f"Error guardando config: {e}")

    # Getters y Setters útiles
    def get(self, clave):
        return self.datos.get(clave)

    def set(self, clave, valor):
        self.datos[clave] = valor