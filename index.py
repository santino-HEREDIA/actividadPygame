import pygame
import random
import sys
import os

pygame.init()

# --- Configuración ---
ANCHO, ALTO = 800, 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Detección Rápida - Stop CO")
fuente = pygame.font.Font(None, 40)
reloj = pygame.time.Clock()

# --- Cargar imágenes ---
def cargar_imagen(nombre, tamano=None):
    if os.path.exists(nombre):
        img = pygame.image.load(nombre).convert_alpha()
        if tamano:
            img = pygame.transform.scale(img, tamano)
        return img
    else:
        print(f"Aviso: no se encontró {nombre}")
        superficie = pygame.Surface((60, 60))
        superficie.fill((255, 0, 0))
        return superficie

fondo = cargar_imagen("fondo.jpg", (ANCHO, ALTO))
img_humo = cargar_imagen("humo.png", (60, 60))
img_planta = cargar_imagen("tl.webp", (60, 60))

# --- Variables de juego ---
puntos = 0
fallos = 0
nivel = 1
tiempo_spawn = 1500
ultimo_spawn = 0
objetos = []
game_over = False

# --- Clases ---
class Objeto:
    def __init__(self, x, y, es_peligroso=True):
        self.rect = pygame.Rect(x, y, 60, 60)
        self.es_peligroso = es_peligroso
        self.tiempo_creado = pygame.time.get_ticks()
        self.img = img_humo if es_peligroso else img_planta

# --- Funciones ---
def generar_objeto():
    x = random.randint(50, ANCHO - 110)
    y = random.randint(100, ALTO - 110)
    es_peligroso = random.random() < 0.7  # 70% son humos
    objetos.append(Objeto(x, y, es_peligroso))

def reiniciar():
    global puntos, fallos, nivel, tiempo_spawn, objetos, game_over
    puntos = 0
    fallos = 0
    nivel = 1
    tiempo_spawn = 1500
    objetos = []
    game_over = False

# --- Loop principal ---
corriendo = True
while corriendo:
    tiempo_actual = pygame.time.get_ticks()

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            corriendo = False
        if evento.type == pygame.KEYDOWN and game_over:
            if evento.key == pygame.K_r:
                reiniciar()
            elif evento.key == pygame.K_ESCAPE:
                corriendo = False
        if evento.type == pygame.MOUSEBUTTONDOWN and not game_over:
            pos = pygame.mouse.get_pos()
            for obj in objetos[:]:
                if obj.rect.collidepoint(pos):
                    if obj.es_peligroso:
                        puntos += 1
                    else:
                        fallos += 1
                    objetos.remove(obj)

    if not game_over:
        if tiempo_actual - ultimo_spawn > tiempo_spawn:
            generar_objeto()
            ultimo_spawn = tiempo_actual

        for obj in objetos[:]:
            if tiempo_actual - obj.tiempo_creado > 1200:
                if obj.es_peligroso:
                    fallos += 1
                objetos.remove(obj)

        if puntos > 0 and puntos % 10 == 0:
            nivel = puntos // 10 + 1
            tiempo_spawn = max(500, 1500 - (nivel * 100))

        if fallos >= 3:
            game_over = True

    # --- Dibujar ---
    pantalla.blit(fondo, (0, 0))
    texto = fuente.render(f"Puntos: {puntos}   Fallos: {fallos}   Nivel: {nivel}", True, (255, 255, 255))
    pantalla.blit(texto, (20, 20))

    for obj in objetos:
        pantalla.blit(obj.img, obj.rect.topleft)

    if game_over:
        overlay = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        pantalla.blit(overlay, (0, 0))
        msg = fuente.render("💀 Juego terminado 💀", True, (255, 255, 255))
        sub = fuente.render("Presiona R para reiniciar o ESC para salir", True, (255, 255, 255))
        pantalla.blit(msg, ((ANCHO - msg.get_width()) // 2, ALTO // 2 - 40))
        pantalla.blit(sub, ((ANCHO - sub.get_width()) // 2, ALTO // 2 + 10))

    pygame.display.flip()
    reloj.tick(60)

pygame.quit()
sys.exit()
