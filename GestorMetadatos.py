import mutagen
from mutagen.easyid3 import EasyID3
from mutagen.id3 import ID3NoHeaderError
from mutagen.id3 import ID3, COMM


class GestorMetadatos:
    def obtener_tags(self, ruta_archivo):
        """Lee los tags y devuelve un diccionario simple."""
        datos = {"title": "", "artist": "", "date": "", "comment": ""}
        try:
            # EasyID3 simplifica mucho el trabajo con MP3
            audio = mutagen.File(ruta_archivo, easy=True)

            if audio:
                # Extraemos los datos si existen (devuelve listas, cogemos el primer elemento)
                datos["title"] = audio.get("title", [""])[0]
                datos["artist"] = audio.get("artist", [""])[0]
                datos["date"] = audio.get("date", [""])[0]

                # 2. Leemos Comentarios (Truco para MP3)
                # EasyID3 a veces no lee bien el frame 'COMM', así que usamos ID3 estándar
                if ruta_archivo.lower().endswith(".mp3"):
                    audio_mp3 = ID3(ruta_archivo)
                    # Buscamos frames que empiecen por COMM
                    for key in audio_mp3.keys():
                        if key.startswith("COMM"):
                            datos["comment"] = audio_mp3[key].text[0]
                            break
                else:
                    # Para FLAC/OGG el comentario suele ser 'comment' o 'description'
                    if audio:
                        datos["comment"] = audio.get("comment", [""])[0]

        except Exception as e:
            print(f"Error leyendo tags: {e}")

        return datos

    def guardar_tags(self, ruta_archivo, nuevos_datos):
        """Recibe un diccionario y lo guarda en el archivo."""
        try:
            # Cargamos el archivo en modo edición
            audio = mutagen.File(ruta_archivo, easy=True)

            # 2. ¡BORRADO TOTAL! (Cumple tu requisito de dejar el resto vacío)
            # Esto elimina carátulas, álbum, género, número de pista, etc.
            audio.delete()

            # 3. Re-crear etiquetas vacías
            try:
                audio.add_tags()
            except Exception as e:
                pass

            # 4. Asignar los campos estándar soportados por EasyID3
            if nuevos_datos["title"]: audio["title"] = nuevos_datos["title"]
            if nuevos_datos["artist"]: audio["artist"] = nuevos_datos["artist"]
            if nuevos_datos["date"]: audio["date"] = nuevos_datos["date"]

            # Guardamos los cambios básicos
            audio.save()

            # 5. Manejo especial para COMENTARIOS en MP3
            # (EasyID3 no soporta escribir 'comment' directamente en MP3 estándar)
            if ruta_archivo.lower().endswith(".mp3") and nuevos_datos["comment"]:
                audio_id3 = ID3(ruta_archivo)
                # Añadimos el frame COMM (Comentario), idioma 'eng' (o 'spa'), sin descripción
                audio_id3.add(COMM(encoding=3, lang='eng', desc='', text=nuevos_datos["comment"]))
                audio_id3.save()

            # Para otros formatos (FLAC/OGG), intentamos guardarlo normal
            elif not ruta_archivo.lower().endswith(".mp3") and nuevos_datos["comment"]:
                # Recargamos para asegurar
                audio = mutagen.File(ruta_archivo, easy=True)
                audio["comment"] = nuevos_datos["comment"]
                audio.save()

            return True

        except Exception as e:
            print(f"Error guardando tags: {e}")
            return False

        #     # Si el archivo no tenía tags previos, a veces hay que crearlos (caso MP3)
        #     if audio is None:
        #         try:
        #             audio = EasyID3(ruta_archivo)
        #         except ID3NoHeaderError:
        #             audio = mutagen.File(ruta_archivo, easy=True)
        #             audio.add_tags()
        #
        #     # Actualizamos campos
        #     if audio is not None:
        #         audio["title"] = nuevos_datos["title"]
        #         audio["artist"] = nuevos_datos["artist"]
        #         audio["album"] = nuevos_datos["album"]
        #         audio["genre"] = nuevos_datos["genre"]
        #         audio.save()
        #         return True
        # except Exception as e:
        #     print(f"Error guardando tags: {e}")
        #     return False
        # return False