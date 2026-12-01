import pygame

class ReproductorAudio:
    def __init__(self):
        pygame.mixer.init()
        self._esta_reproduciendo = False
        self.pausado = False

    def reproducir(self, ruta_archivo):
        """Detiene lo anterior y reproduce el nuevo archivo."""
        try:
            self.detener()
            pygame.mixer.music.load(ruta_archivo)
            pygame.mixer.music.play()
            self._esta_reproduciendo = True
        except Exception as e:
            print(f"Error de audio: {e}")

    def detener(self):
        """Detiene la música y libera el archivo."""
        pygame.mixer.music.stop()
        pygame.mixer.music.unload()  # Crucial para poder mover el archivo después
        self._esta_reproduciendo = False

    def alternar_pausa(self):
        """Pausa o reanuda si ya hay algo cargado."""
        if not pygame.mixer.music.get_busy() and not self.pausado: return False

        if self.pausado:
            pygame.mixer.music.unpause()
            self.pausado = False
        else:
            pygame.mixer.music.pause()
            self.pausado = True
        return self.pausado

    def saltar_a(self, segundos):
        """Adelanta o retrocede a la posición en segundos."""
        try:
            # rewind() es necesario antes de set_pos en algunos formatos como mp3
            pygame.mixer.music.rewind()
            pygame.mixer.music.set_pos(segundos)
        except Exception as e:
            print(f"Error al saltar (seek): {e}")