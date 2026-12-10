import pygame
import random
import math
import sys

# ==========================================================
# LA ULTIMA ALMA - Juego hecho con Pygame
# Controles: flechas o WASD para moverse
# ==========================================================

pygame.init()

ANCHO = 900
ALTO = 600
PANTALLA = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("La Ultima Alma")

RELOJ = pygame.time.Clock()
FPS = 60

# Colores
NEGRO = (8, 10, 20)
AZUL_NOCHE = (14, 20, 38)
GRIS_CALLE = (38, 42, 55)
GRIS_BORDE = (70, 76, 91)
BLANCO = (240, 240, 245)
CELESTE = (100, 220, 255)
AMARILLO = (255, 220, 120)
VIOLETA = (185, 120, 255)
ROJO = (230, 65, 85)
VERDE = (110, 220, 160)

FUENTE = pygame.font.SysFont("arial", 24)
FUENTE_CHICA = pygame.font.SysFont("arial", 18)
FUENTE_TITULO = pygame.font.SysFont("arial", 54)
FUENTE_GRANDE = pygame.font.SysFont("arial", 34)

# Estados del juego
MENU = "menu"
JUGANDO = "jugando"
GAME_OVER = "game_over"
FINAL = "final"
estado = MENU

# Datos del juego
nivel = 1
puntos = 0
almas_nivel = 0
tiempo_inicio = 0
duracion_nivel = 45

# Personaje
jugadora = pygame.Rect(70, 270, 24, 32)
velocidad_jugadora = 4

# Monstruo
monstruo = pygame.Rect(700, 270, 30, 34)
velocidad_monstruo = 2
direccion_monstruo = 1

# Objetos y mapa
almas = []
paredes = []
puerta = pygame.Rect(820, 245, 38, 75)
mensaje = ""
mensaje_hasta = 0


def texto( contenido, fuente, color, x, y, centrado=False):
    imagen = fuente.render(contenido, True, color)
    rect = imagen.get_rect()
    if centrado:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    PANTALLA.blit(imagen, rect)


def crear_nivel(numero):
    """Prepara el mapa, las almas y la dificultad del nivel."""
    global jugadora, monstruo, almas, paredes, puerta
    global velocidad_monstruo, duracion_nivel, tiempo_inicio, almas_nivel

    jugadora = pygame.Rect(55, 275, 24, 32)
    monstruo = pygame.Rect(650, 275, 30, 34)
    puerta = pygame.Rect(825, 250, 38, 75)
    almas = []
    paredes = []
    almas_nivel = 0

    # Las casas son obstaculos; se puede caminar por las calles libres.
    if numero == 1:
        duracion_nivel = 50
        velocidad_monstruo = 2
        casas = [
            (110, 65, 130, 100), (310, 65, 145, 100),
            (535, 65, 135, 100), (700, 65, 90, 100),
            (110, 420, 130, 105), (310, 420, 145, 105),
            (535, 420, 135, 105), (700, 420, 90, 105)
        ]
        cantidad_almas = 8
    elif numero == 2:
        duracion_nivel = 45
        velocidad_monstruo = 2.6
        casas = [
            (90, 55, 150, 110), (290, 55, 125, 110),
            (490, 55, 155, 110), (720, 55, 100, 110),
            (90, 430, 150, 95), (290, 430, 125, 95),
            (490, 430, 155, 95), (720, 430, 100, 95),
            (365, 235, 100, 95)
        ]
        cantidad_almas = 10
    else:
        duracion_nivel = 40
        velocidad_monstruo = 3.2
        casas = [
            (90, 55, 135, 110), (275, 55, 125, 110),
            (465, 55, 135, 110), (660, 55, 135, 110),
            (90, 430, 135, 95), (275, 430, 125, 95),
            (465, 430, 135, 95), (660, 430, 135, 95),
            (290, 235, 90, 90), (520, 235, 90, 90)
        ]
        cantidad_almas = 12

    for casa in casas:
        paredes.append(pygame.Rect(casa))

    # Ubicaciones posibles para las almas: evitamos ponerlas dentro de casas.
    intentos = 0
    while len(almas) < cantidad_almas and intentos < 3000:
        intentos += 1
        x = random.randint(45, ANCHO - 65)
        y = random.randint(190, 390)
        alma_rect = pygame.Rect(x, y, 18, 18)

        zona_inicio = pygame.Rect(35, 220, 70, 120)
        zona_puerta = pygame.Rect(800, 210, 85, 150)

        if any(alma_rect.colliderect(casa.inflate(12, 12)) for casa in paredes):
            continue
        if alma_rect.colliderect(zona_inicio) or alma_rect.colliderect(zona_puerta):
            continue
        if any(alma_rect.colliderect(otra.inflate(20, 20)) for otra in almas):
            continue
        almas.append(alma_rect)

    tiempo_inicio = pygame.time.get_ticks()


def dibujar_ciudad():
    PANTALLA.fill(AZUL_NOCHE)

    # Pequeñas estrellas
    for i in range(45):
        x = (i * 137 + 31) % ANCHO
        y = (i * 71 + 12) % 175
        pygame.draw.circle(PANTALLA, (65, 75, 105), (x, y), 1)

    # Calles horizontales y veredas
    pygame.draw.rect(PANTALLA, GRIS_CALLE, (0, 175, ANCHO, 240))
    pygame.draw.line(PANTALLA, GRIS_BORDE, (0, 185), (ANCHO, 185), 3)
    pygame.draw.line(PANTALLA, GRIS_BORDE, (0, 405), (ANCHO, 405), 3)

    # Línea central discontinua
    for x in range(0, ANCHO, 55):
        pygame.draw.line(PANTALLA, (90, 86, 83), (x, 295), (x + 28, 295), 3)

    # Casas
    for casa in paredes:
        pygame.draw.rect(PANTALLA, (28, 31, 47), casa, border_radius=5)
        pygame.draw.rect(PANTALLA, (72, 77, 98), casa, 2, border_radius=5)
        # Techo
        techo = [(casa.left - 5, casa.top + 8),
                 (casa.centerx, casa.top - 15),
                 (casa.right + 5, casa.top + 8)]
        pygame.draw.polygon(PANTALLA, (48, 48, 70), techo)
        # Ventanas
        for wx in (casa.left + 22, casa.right - 38):
            if wx + 16 < casa.right:
                pygame.draw.rect(PANTALLA, (180, 155, 95), (wx, casa.top + 28, 16, 20), border_radius=2)
                pygame.draw.line(PANTALLA, (75, 70, 70), (wx + 8, casa.top + 28), (wx + 8, casa.top + 48), 2)
        pygame.draw.rect(PANTALLA, (75, 54, 52),
                         (casa.centerx - 10, casa.bottom - 28, 20, 28))

    # Faroles
    for x in (270, 480, 690):
        pygame.draw.line(PANTALLA, (90, 95, 115), (x, 205), (x, 245), 4)
        pygame.draw.circle(PANTALLA, (255, 220, 130), (x, 205), 8)
        pygame.draw.circle(PANTALLA, (90, 75, 55), (x, 205), 12, 2)

    # Puerta de salida
    pygame.draw.rect(PANTALLA, (70, 40, 85), puerta, border_radius=5)
    pygame.draw.rect(PANTALLA, VIOLETA, puerta, 3, border_radius=5)
    pygame.draw.circle(PANTALLA, AMARILLO, (puerta.right - 8, puerta.centery), 3)
    texto("SALIDA", FUENTE_CHICA, BLANCO, puerta.centerx, puerta.bottom + 8, True)


def dibujar_alma(alma, color=CELESTE):
    # Halo y centro brillante
    centro = alma.center
    pygame.draw.circle(PANTALLA, (35, 75, 115), centro, 15)
    pygame.draw.circle(PANTALLA, color, centro, 9)
    pygame.draw.circle(PANTALLA, (235, 255, 255), centro, 4)


def dibujar_jugadora():
    # Personaje simple estilo pixel-art
    pygame.draw.circle(PANTALLA, (205, 155, 125), (jugadora.centerx, jugadora.top + 7), 8)
    pygame.draw.rect(PANTALLA, (70, 155, 205),
                     (jugadora.left + 4, jugadora.top + 15, 16, 12), border_radius=3)
    pygame.draw.line(PANTALLA, (205, 155, 125),
                     (jugadora.left + 6, jugadora.bottom - 5),
                     (jugadora.left + 4, jugadora.bottom), 4)
    pygame.draw.line(PANTALLA, (205, 155, 125),
                     (jugadora.right - 6, jugadora.bottom - 5),
                     (jugadora.right - 4, jugadora.bottom), 4)


def dibujar_monstruo():
    # Sombra con ojos rojos
    pygame.draw.ellipse(PANTALLA, (5, 5, 12), monstruo.inflate(14, 8))
    pygame.draw.circle(PANTALLA, ROJO, (monstruo.left + 9, monstruo.top + 13), 3)
    pygame.draw.circle(PANTALLA, ROJO, (monstruo.right - 9, monstruo.top + 13), 3)


def mover_rectangulo(rect, dx, dy, obstaculos):
    # Mover por ejes separados para no atravesar paredes.
    rect.x += dx
    rect.clamp_ip(PANTALLA.get_rect())
    for obstaculo in obstaculos:
        if rect.colliderect(obstaculo):
            if dx > 0:
                rect.right = obstaculo.left
            elif dx < 0:
                rect.left = obstaculo.right

    rect.y += dy
    rect.clamp_ip(PANTALLA.get_rect())
    for obstaculo in obstaculos:
        if rect.colliderect(obstaculo):
            if dy > 0:
                rect.bottom = obstaculo.top
            elif dy < 0:
                rect.top = obstaculo.bottom


def reiniciar_juego():
    global nivel, puntos, estado
    nivel = 1
    puntos = 0
    crear_nivel(nivel)
    estado = JUGANDO


def dibujar_interfaz(tiempo_restante):
    pygame.draw.rect(PANTALLA, (8, 10, 20), (0, 0, ANCHO, 42))
    texto(f"Nivel: {nivel}/3", FUENTE_CHICA, BLANCO, 18, 10)
    texto(f"Almas: {almas_nivel}", FUENTE_CHICA, CELESTE, 160, 10)
    texto(f"Puntos: {puntos}", FUENTE_CHICA, AMARILLO, 290, 10)
    color_tiempo = ROJO if tiempo_restante <= 10 else BLANCO
    texto(f"Tiempo: {tiempo_restante}", FUENTE_CHICA, color_tiempo, 440, 10)
    texto("Mover: flechas o WASD", FUENTE_CHICA, (175, 180, 200), 590, 10)


def pantalla_centrada(titulo, subtitulo, instruccion=None):
    PANTALLA.fill(NEGRO)
    # Luces decorativas
    for i in range(9):
        x = 90 + i * 90
        y = 130 + int(math.sin(pygame.time.get_ticks() / 400 + i) * 12)
        pygame.draw.circle(PANTALLA, (30, 65, 100), (x, y), 15)
        pygame.draw.circle(PANTALLA, CELESTE, (x, y), 5)
    texto(titulo, FUENTE_TITULO, CELESTE, ANCHO // 2, 225, True)
    texto(subtitulo, FUENTE, BLANCO, ANCHO // 2, 300, True)
    if instruccion:
        texto(instruccion, FUENTE_CHICA, (190, 190, 210), ANCHO // 2, 390, True)


# Bucle principal
while True:
    RELOJ.tick(FPS)

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if evento.type == pygame.KEYDOWN:
            if estado == MENU and evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                reiniciar_juego()
            elif estado in (GAME_OVER, FINAL) and evento.key == pygame.K_r:
                estado = MENU
            elif estado == JUGANDO and evento.key == pygame.K_ESCAPE:
                estado = MENU

    teclas = pygame.key.get_pressed()

    if estado == MENU:
        pantalla_centrada("LA ULTIMA ALMA",
                          "Busca las luces, evita a la sombra y encuentra la puerta.",
                          "ENTER o ESPACIO para comenzar | ESC durante el juego vuelve al menu")
        texto("Recolecta almas para conseguir puntos. Tienes tres niveles.",
              FUENTE_CHICA, VIOLETA, ANCHO // 2, 345, True)

    elif estado == JUGANDO:
        dx = 0
        dy = 0
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            dx -= velocidad_jugadora
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            dx += velocidad_jugadora
        if teclas[pygame.K_UP] or teclas[pygame.K_w]:
            dy -= velocidad_jugadora
        if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
            dy += velocidad_jugadora

        # Normalizar diagonal para que no sea mas rapida
        if dx != 0 and dy != 0:
            dx = int(dx * 0.707)
            dy = int(dy * 0.707)

        mover_rectangulo(jugadora, dx, dy, paredes)

        # Monstruo patrulla y sigue a la protagonista si esta cerca
        diferencia_x = jugadora.centerx - monstruo.centerx
        diferencia_y = jugadora.centery - monstruo.centery
        distancia = math.hypot(diferencia_x, diferencia_y)

        if distancia < 270 and distancia > 0:
            mx = round((diferencia_x / distancia) * velocidad_monstruo)
            my = round((diferencia_y / distancia) * velocidad_monstruo)
            mover_rectangulo(monstruo, mx, my, paredes)
        else:
            monstruo.x += direccion_monstruo * velocidad_monstruo
            if monstruo.left < 350 or monstruo.right > 790:
                direccion_monstruo *= -1

        # Recolectar almas
        for alma in almas[:]:
            if jugadora.colliderect(alma.inflate(8, 8)):
                almas.remove(alma)
                almas_nivel += 1
                puntos += 10

        # Tiempo del nivel
        segundos_pasados = (pygame.time.get_ticks() - tiempo_inicio) // 1000
        tiempo_restante = max(0, duracion_nivel - segundos_pasados)

        # Dibujar escenario
        dibujar_ciudad()
        for alma in almas:
            dibujar_alma(alma)
        dibujar_alma(pygame.Rect(0, 0, 18, 18), VIOLETA) if False else None
        dibujar_jugadora()
        dibujar_monstruo()
        dibujar_interfaz(tiempo_restante)

        if pygame.time.get_ticks() < mensaje_hasta:
            texto(mensaje, FUENTE_CHICA, AMARILLO, ANCHO // 2, 55, True)

        # Perder si toca al monstruo o se termina el tiempo
        if jugadora.colliderect(monstruo):
            estado = GAME_OVER
        elif tiempo_restante <= 0:
            estado = GAME_OVER
        elif jugadora.colliderect(puerta):
            if nivel < 3:
                nivel += 1
                crear_nivel(nivel)
            else:
                estado = FINAL

    elif estado == GAME_OVER:
        pantalla_centrada("TE ATRAPO LA SOMBRA",
                          f"Conseguiste {puntos} puntos.",
                          "Pulsa R para volver al menu y probar otra vez.")
        texto("Consejo: puedes ir directo a la puerta o arriesgarte por mas almas.",
              FUENTE_CHICA, VIOLETA, ANCHO // 2, 350, True)

    elif estado == FINAL:
        PANTALLA.fill((7, 8, 18))
        # Luz que representa al familiar
        centro = (ANCHO // 2, 205)
        pygame.draw.circle(PANTALLA, (35, 55, 100), centro, 100)
        pygame.draw.circle(PANTALLA, (65, 110, 170), centro, 70)
        pygame.draw.circle(PANTALLA, (135, 205, 255), centro, 38)
        pygame.draw.circle(PANTALLA, (245, 255, 255), centro, 17)
        texto("LA ENCONTRO", FUENTE_TITULO, CELESTE, ANCHO // 2, 340, True)
        texto("Entre todas las luces, encontro el alma que buscaba.",
              FUENTE, BLANCO, ANCHO // 2, 405, True)
        texto("Algunas personas nunca dejan de acompañarnos.",
              FUENTE_CHICA, VIOLETA, ANCHO // 2, 445, True)
        texto(f"Puntuacion final: {puntos}", FUENTE, AMARILLO, ANCHO // 2, 490, True)
        texto("Pulsa R para volver al menu.", FUENTE_CHICA, (190, 190, 210),
              ANCHO // 2, 540, True)

    pygame.display.flip()
