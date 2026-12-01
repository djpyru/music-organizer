# 🎧 Organizador DJ PYRU

Aplicación de escritorio para DJs que agiliza la **criba de música**: escucha cada tema y decide con una sola tecla si lo guardas o lo descartas, mientras corriges sus etiquetas sobre la marcha.

Pensada para esas carpetas de descargas con cientos de tracks sin revisar: abres la app, le das al play y vas limpiando la carpeta sin tocar el explorador de archivos.

![Ventana principal](docs/screenshots/principal.png)

## ✨ Características

- **Reproductor integrado** con play/pausa y barra de progreso para saltar a cualquier punto del tema.
- **Clasificación con una tecla**:
  - `A` → guarda el tema en la carpeta que elijas.
  - `D` → lo manda a la carpeta de descartes.
  - `Ctrl+Z` → deshace el último movimiento y devuelve el tema a la lista.
- **Accesos rápidos a carpetas**: al guardar aparece una ventana con tu carpeta por defecto y tus carpetas favoritas (Techno, House, Reggaetón…), o puedes elegir cualquier otra.
- **Editor de tags ID3**: título, artista, año y comentario.
- **Renombrado automático**: al guardar un tema, el archivo se renombra con el título que hayas puesto.
- **Carpeta de respaldo**: si la carpeta elegida falla, el tema se mueve a la carpeta por defecto en lugar de perderse.
- **Configuración persistente**: tus carpetas y accesos rápidos se recuerdan entre sesiones.
- Multiplataforma: **Windows, macOS y Linux**.

![Selección de destino](docs/screenshots/destino.png)

## ⌨️ Atajos de teclado

| Tecla | Acción |
|-------|--------|
| `Espacio` | Play / Pausa |
| `A` | Guardar el tema (abre la selección de destino) |
| `D` | Descartar el tema |
| `Ctrl+Z` / `Cmd+Z` | Deshacer el último movimiento |

> Los atajos se desactivan automáticamente mientras escribes en los campos de tags, así que puedes editar sin miedo a mover archivos por error.

## 🚀 Instalación

Requisitos: **Python 3.9 o superior**.

### Con conda

```bash
git clone git@github.com:djpyru/music-organizer.git
cd music-organizer
conda env create -f environment.yml
conda activate music-organizer
python gui.py
```

### Con pip

```bash
git clone https://github.com/djpyru/music-organizer.git
cd music-organizer
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
python gui.py
```

## 🛠️ Uso

1. Abre **Opciones → ⚙️ Configuración** y elige:
   - **Carpeta origen**: donde están los temas por revisar.
   - **Carpeta de descartes**: adonde van los temas que descartes con `D`.
   - **Carpeta por defecto**: destino principal al guardar con `A`.
   - **Accesos rápidos**: carpetas extra que aparecerán como botones al guardar.
2. Selecciona un tema de la lista para empezar a reproducirlo.
3. Corrige los tags en el panel derecho y pulsa **💾 Guardar Tags**.
4. Pulsa `A` para guardarlo o `D` para descartarlo. La app pasa al siguiente tema automáticamente.

![Configuración](docs/screenshots/configuracion.png)

La configuración se guarda en:

- **Windows**: `%APPDATA%\OrganizadorDjPyru\`
- **macOS**: `~/Library/Application Support/OrganizadorDjPyru/`
- **Linux**: `~/.config/OrganizadorDjPyru/`

## ⚠️ A tener en cuenta

- **Al guardar los tags se borran el resto de metadatos** del archivo (carátula, álbum, género, número de pista…) y solo se conservan título, artista, año y comentario. Es intencionado, para dejar los archivos limpios, pero tenlo en cuenta si quieres conservar la carátula.
- Al guardar con `A`, el archivo se renombra con el campo **Título**. Si lo dejas vacío, el archivo se quedará sin nombre útil.
- Formatos soportados por defecto: **MP3**.

## 📦 Crear un ejecutable

El proyecto incluye un archivo `.spec` de [PyInstaller](https://pyinstaller.org/) para generar la app de macOS:

```bash
pip install pyinstaller
pyinstaller OrganizadorDjPyru.spec
```

> El `.spec` está configurado para macOS con Apple Silicon (`arm64`). Para Windows puedes generar el `.exe` con:
> ```bash
> pyinstaller gui.py --name OrganizadorDjPyru --windowed --onefile --icon icono_win.ico
> ```

## 🧱 Estructura del proyecto

```
├── gui.py                   # Ventana principal y punto de entrada
├── Reproductor.py           # Reproducción de audio (pygame)
├── GestorArchivos.py        # Mover, restaurar y renombrar archivos
├── GestorMetadatos.py       # Lectura y escritura de tags (mutagen)
├── Configuracion.py         # Configuración persistente en JSON
├── VentanaConfiguracion.py  # Ventana de ajustes
├── VentanaDestino.py        # Ventana de selección de carpeta al guardar
└── OrganizadorDjPyru.spec   # Configuración de PyInstaller
```

## 🧰 Tecnologías

- [Python](https://www.python.org/) + Tkinter
- [pygame](https://www.pygame.org/): reproducción de audio
- [mutagen](https://mutagen.readthedocs.io/): lectura y escritura de metadatos

## 📄 Licencia

Distribuido bajo la licencia **GNU GPL v3.0**. Consulta el archivo [LICENSE](LICENSE) para más detalles.

---

Hecho por **DJ PYRU** 🎶
