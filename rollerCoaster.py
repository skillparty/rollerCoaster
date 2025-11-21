import pygame
import math
import random

# --- CONFIGURACIÓN INICIAL ---
pygame.init()
ANCHO = 800
ALTO = 600
PANTALLA = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Carrusel Jumper - Estilo Digital Chocolate")
RELOJ = pygame.time.Clock()

# Colores
BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
AZUL_CIELO = (135, 206, 235)
VERDE_PASTO = (34, 139, 34)
ROJO = (220, 20, 60)
GRIS = (100, 100, 100)
AMARILLO = (255, 215, 0)

# --- FÍSICA Y JUEGO ---
GRAVEDAD = 0.5
VELOCIDAD_MAX = 15
ACELERACION = 0.2
FRICCION = 0.05
FUERZA_SALTO_RAMPA = 1.2 # Multiplicador al salir de una rampa

class Vagon:
    def __init__(self, x, y, es_lider=False, indice=0):
        self.x = x
        self.y = y
        self.es_lider = es_lider
        self.ancho = 40
        self.alto = 25
        self.vy = 0
        self.vx = 0
        self.en_aire = False
        self.angulo = 0
        self.indice = indice # Para darle color distinto
        
    def dibujar(self, superficie, camara_x):
        # Rotación simple visual
        rect_surf = pygame.Surface((self.ancho, self.alto), pygame.SRCALPHA)
        color = ROJO if self.es_lider else (200, 50 + self.indice*40, 50)
        pygame.draw.rect(rect_surf, color, (0, 0, self.ancho, self.alto))
        pygame.draw.rect(rect_surf, NEGRO, (0, 0, self.ancho, self.alto), 2) # Borde
        
        # Ruedas
        pygame.draw.circle(rect_surf, NEGRO, (10, self.alto), 5)
        pygame.draw.circle(rect_surf, NEGRO, (self.ancho-10, self.alto), 5)

        rotado = pygame.transform.rotate(rect_surf, self.angulo)
        rect = rotado.get_rect(center=(self.x - camara_x, self.y))
        superficie.blit(rotado, rect.topleft)

class PowerUp:
    def __init__(self, x, y, tipo):
        self.x = x
        self.y = y
        self.tipo = tipo # 'vagon' o 'puntos'
        self.ancho = 30
        self.alto = 30
        self.recogido = False

    def dibujar(self, superficie, camara_x):
        if self.recogido: return
        
        rect = pygame.Rect(self.x - camara_x, self.y, self.ancho, self.alto)
        if self.tipo == 'vagon':
            pygame.draw.circle(superficie, (0, 255, 0), rect.center, 15) # Verde para vida/vagon
            # Dibujar un '+'
            pygame.draw.line(superficie, (255, 255, 255), (rect.centerx - 8, rect.centery), (rect.centerx + 8, rect.centery), 3)
            pygame.draw.line(superficie, (255, 255, 255), (rect.centerx, rect.centery - 8), (rect.centerx, rect.centery + 8), 3)
        else:
            pygame.draw.circle(superficie, (255, 215, 0), rect.center, 15) # Dorado para puntos
            # Dibujar '$'
            pygame.draw.line(superficie, NEGRO, (rect.centerx, rect.centery - 8), (rect.centerx, rect.centery + 8), 2)

class Juego:
    def __init__(self):
        self.nivel_actual = 1
        self.max_niveles = 3
        self.cargar_nivel(self.nivel_actual)
        
        self.game_over = False
        self.puntuacion = 0 # Sistema de puntuación global
        self.tiempo_aire = 0 
        self.mensaje = f"NIVEL {self.nivel_actual}"
        self.tiempo_mensaje = 120

    def cargar_nivel(self, nivel):
        self.vagones = []
        # Crear 4 vagones (1 lider + 3 seguidores)
        # Ajustamos posición inicial Y para que no caigan al vacío al generar el mapa
        start_y = 400 
        for i in range(4):
            self.vagones.append(Vagon(200 - i*45, start_y, i==0, i))
        
        self.velocidad = 0
        self.camara_x = 0
        self.distancia_recorrida = 0
        self.puntos = []
        self.powerups = []
        
        # Generar Pista estilo Roller Coaster
        x = 0
        y = start_y
        self.puntos.append(pygame.math.Vector2(x, y))

        # Definición de tramos (tipo, longitud, parametro_altura)
        tramos = []
        if nivel == 1:
            tramos = [
                ('recta', 500, 0),          # Inicio
                ('subida', 1000, -300),     # Lift Hill (sube 300px)
                ('recta', 200, 0),          # Cima
                ('bajada', 800, 300),       # Gran Caída
                ('colina', 600, 100),       # Camelback
                ('colina', 800, 150),       # Camelback grande
                ('recta', 1000, 0)          # Final
            ]
        elif nivel == 2:
            tramos = [
                ('recta', 500, 0),
                ('subida', 1200, -400),
                ('bajada', 1000, 400),
                ('loop', 800, 200),         # "Loop" (bajada y subida rápida)
                ('colina', 500, 100),
                ('colina', 500, 100),
                ('recta', 1000, 0)
            ]
        else:
            # Nivel generado
            tramos = [('recta', 500, 0)]
            for _ in range(10):
                tramos.append(('colina', 800, random.randint(50, 200)))
            tramos.append(('recta', 1000, 0))

        # Construir puntos
        for tipo, dx, param in tramos:
            pasos = int(dx / 20)
            y_inicio = y
            for i in range(1, pasos + 1):
                x += 20
                progreso = i / pasos
                
                if tipo == 'recta':
                    y = y_inicio + param * progreso
                elif tipo == 'subida': # Lift hill mecánico (recto)
                    y = y_inicio + param * progreso
                elif tipo == 'bajada': # Caída curva
                    # Easing para caída suave al principio y rápida al final
                    y = y_inicio + param * (progreso ** 2)
                elif tipo == 'colina': # Seno (sube y baja)
                    y = y_inicio - math.sin(progreso * math.pi) * param
                elif tipo == 'loop': # Valle profundo
                    y = y_inicio + math.sin(progreso * math.pi) * param

                self.puntos.append(pygame.math.Vector2(x, y))
        
        self.meta_x = x - 200 # Meta antes del final del track

        # Generar Power-ups
        for x_pos in range(800, int(self.meta_x), 400):
            if random.random() < 0.5:
                altura_suelo, _ = self.obtener_altura_suelo(x_pos)
                # Ponerlos siguiendo la curva pero flotando
                y_pos = altura_suelo - 60 
                tipo = 'vagon' if random.random() < 0.1 else 'puntos'
                self.powerups.append(PowerUp(x_pos, y_pos, tipo))

    def obtener_altura_suelo(self, x):
        # Buscar el segmento de suelo correspondiente a X
        for i in range(len(self.puntos) - 1):
            p1 = self.puntos[i]
            p2 = self.puntos[i+1]
            if p1.x <= x <= p2.x:
                # Interpolación lineal para saber la altura exacta en ese punto X
                ratio = (x - p1.x) / (p2.x - p1.x)
                altura = p1.y + (p2.y - p1.y) * ratio
                angulo_segmento = math.degrees(math.atan2(p1.y - p2.y, p2.x - p1.x))
                return altura, angulo_segmento
        return 600, 0 # Caída al vacío si se acaba el mapa

    def actualizar(self):
        if self.game_over: return

        keys = pygame.key.get_pressed()
        
        # Control del jugador (Solo afecta la velocidad global del tren)
        if keys[pygame.K_RIGHT]:
            self.velocidad += ACELERACION
        elif keys[pygame.K_LEFT]:
            self.velocidad -= ACELERACION
        
        # Fricción natural
        self.velocidad *= (1 - FRICCION)
        self.velocidad = max(0, min(self.velocidad, VELOCIDAD_MAX))
        
        self.distancia_recorrida += self.velocidad
        self.puntuacion += int(self.velocidad) # Puntos por distancia
        
        # Lógica para el vagón LÍDER
        lider = self.vagones[0]
        lider.x += self.velocidad
        lider.vy += GRAVEDAD
        lider.y += lider.vy

        suelo_y, angulo_suelo = self.obtener_altura_suelo(lider.x)

        # Colisión con el suelo
        if lider.y >= suelo_y - 15: # 15 es ajuste visual
            # Aterrizaje
            if lider.en_aire:
                # CALCULAR IMPACTO
                diferencia_angulo = abs(lider.angulo - angulo_suelo)
                impacto_vertical = lider.vy
                
                # Condición de perder vagón: Aterrizaje muy fuerte o mal ángulo
                if impacto_vertical > 12 or diferencia_angulo > 40:
                    if len(self.vagones) > 1:
                        self.vagones.pop() # Se desprende el último
                        self.mensaje = "¡VAGÓN PERDIDO! - Aterrizaje brusco"
                        self.tiempo_mensaje = 60
                    else:
                        self.game_over = True
                        self.mensaje = "GAME OVER - Tren destruido"
                else:
                    # Aterrizaje exitoso - Bonus por tiempo en aire
                    bonus = int(self.tiempo_aire * 10)
                    if bonus > 100:
                        self.puntuacion += bonus
                        self.mensaje = f"¡ATERRIZAJE SUAVE! +{bonus}"
                        self.tiempo_mensaje = 40

            lider.y = suelo_y - 15
            lider.vy = 0
            lider.en_aire = False
            self.tiempo_aire = 0
            # Ajustar ángulo al suelo suavemente
            lider.angulo = lider.angulo * 0.8 + angulo_suelo * 0.2 
            
            # Impulso extra si es rampa hacia arriba
            if angulo_suelo > 10 and self.velocidad > 8:
                 lider.vy -= (angulo_suelo / 10) * FUERZA_SALTO_RAMPA
                 lider.y -= 2 # Despegar un poco para evitar fricción inmediata
                 lider.en_aire = True

        else:
            lider.en_aire = True
            self.tiempo_aire += 1
            # En el aire, el ángulo rota lentamente hacia la caída
            lider.angulo -= 1 

        # Lógica para los VAGONES SEGUIDORES (Efecto Serpiente)
        # Los vagones intentan seguir la posición histórica del vagón anterior
        objetivo_distancia = 45
        
        for i in range(1, len(self.vagones)):
            actual = self.vagones[i]
            anterior = self.vagones[i-1]
            
            # Física simple de seguimiento (muelle/resorte rígido)
            dx = anterior.x - actual.x
            dy = anterior.y - actual.y
            dist = math.hypot(dx, dy)
            
            if dist > objetivo_distancia:
                ratio = (dist - objetivo_distancia) / dist
                actual.x += dx * ratio
                actual.y += dy * ratio
                
                # Calcular ángulo visual basado en el anterior
                actual.angulo = math.degrees(math.atan2(-dy, dx))

        # Actualizar cámara para seguir al líder
        self.camara_x = lider.x - 200

        # Verificar Meta
        if lider.x >= self.meta_x:
            self.velocidad = 0
            self.mensaje = "¡NIVEL COMPLETADO!"
            self.tiempo_mensaje = 100
            # Pasar al siguiente nivel después de un momento (lógica simple)
            if self.tiempo_mensaje == 99: # Hack para ejecutar una vez
                 pass 
            # Realmente deberíamos esperar o pulsar tecla, pero hagámoslo automático tras delay
            # Como actualizar corre cada frame, necesitamos un estado de "transición"
            # Por simplicidad, si pasa la meta, cargamos siguiente nivel si pulsa tecla o tras delay
            # Vamos a usar game_over=True pero con mensaje de victoria
            self.game_over = True
            if self.nivel_actual < self.max_niveles:
                self.mensaje = "¡NIVEL COMPLETADO! (R para Siguiente)"
            else:
                self.mensaje = "¡JUEGO COMPLETADO! (R para Reiniciar)"

        # --- LÓGICA DE POWER-UPS ---
        lider_rect = pygame.Rect(lider.x, lider.y, lider.ancho, lider.alto)
        for p in self.powerups[:]: # Copia para poder remover
            if p.recogido: continue
            
            # Rect del powerup (ajustado a coordenadas del mundo)
            p_rect = pygame.Rect(p.x, p.y, p.ancho, p.alto)
            
            if lider_rect.colliderect(p_rect):
                p.recogido = True
                self.powerups.remove(p)
                
                if p.tipo == 'puntos':
                    self.puntuacion += 500
                    self.mensaje = "¡BONUS! +500"
                    self.tiempo_mensaje = 40
                elif p.tipo == 'vagon':
                    if len(self.vagones) < 10: # Límite máximo de vagones
                        ultimo = self.vagones[-1]
                        nuevo_vagon = Vagon(ultimo.x - 45, ultimo.y, False, len(self.vagones))
                        self.vagones.append(nuevo_vagon)
                        self.mensaje = "¡VAGÓN RECUPERADO!"
                        self.tiempo_mensaje = 60
                        self.puntuacion += 1000

    def dibujar(self):
        PANTALLA.fill(AZUL_CIELO)
        
        # Dibujar Estructura (Soportes de Montaña Rusa)
        # Dibujamos líneas verticales desde el track hasta el suelo (ALTO)
        for i in range(0, len(self.puntos), 4): # Cada 4 puntos
            p = self.puntos[i]
            if -50 < p.x - self.camara_x < ANCHO + 50:
                # Soporte principal
                pygame.draw.line(PANTALLA, GRIS, (p.x - self.camara_x, p.y), (p.x - self.camara_x, ALTO), 2)
                # Detalle en la base (opcional)

        # Dibujar Rieles (Track)
        if len(self.puntos) > 1:
            puntos_ajustados = [(p.x - self.camara_x, p.y) for p in self.puntos]
            # Riel grueso (color metal/rojo)
            pygame.draw.lines(PANTALLA, (200, 0, 0), False, puntos_ajustados, 6)
            # Brillo/Detalle superior
            pygame.draw.lines(PANTALLA, (255, 100, 100), False, [(x, y-2) for x,y in puntos_ajustados], 2)

        # Dibujar Power-ups
        for p in self.powerups:
            # Solo dibujar si está en pantalla
            if -50 < p.x - self.camara_x < ANCHO + 50:
                p.dibujar(PANTALLA, self.camara_x)

        # Dibujar Vagones (en orden inverso para que el líder se pinte al final)
        for vagon in reversed(self.vagones):
            vagon.dibujar(PANTALLA, self.camara_x)

        # UI
        fuente = pygame.font.SysFont("Arial", 24)
        txt_vagones = fuente.render(f"Vagones: {len(self.vagones)}", True, NEGRO)
        txt_dist = fuente.render(f"Nivel: {self.nivel_actual}", True, NEGRO)
        txt_score = fuente.render(f"Puntos: {self.puntuacion}", True, NEGRO) # Mostrar puntuación
        
        PANTALLA.blit(txt_vagones, (10, 10))
        PANTALLA.blit(txt_dist, (10, 40))
        PANTALLA.blit(txt_score, (10, 70))

        if self.tiempo_mensaje > 0:
            txt_msg = fuente.render(self.mensaje, True, ROJO)
            rect_msg = txt_msg.get_rect(center=(ANCHO/2, ALTO/2 - 100))
            PANTALLA.blit(txt_msg, rect_msg)
            self.tiempo_mensaje -= 1
            
        if self.game_over:
            msg_final = "PRESIONA R PARA CONTINUAR" if "COMPLETADO" in self.mensaje else "PRESIONA R PARA REINICIAR"
            txt_fin = fuente.render(msg_final, True, NEGRO)
            rect_fin = txt_fin.get_rect(center=(ANCHO/2, ALTO/2))
            PANTALLA.blit(txt_fin, rect_fin)

        pygame.display.flip()

# --- BUCLE PRINCIPAL ---
juego = Juego()

ejecutando = True
while ejecutando:
    RELOJ.tick(60) # 60 FPS
    
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_r and juego.game_over:
                if "COMPLETADO" in juego.mensaje:
                    if juego.nivel_actual < juego.max_niveles:
                        juego.nivel_actual += 1
                        juego.cargar_nivel(juego.nivel_actual)
                        juego.game_over = False
                    else:
                        juego = Juego() # Reiniciar todo
                else:
                    # Reiniciar nivel actual
                    juego.cargar_nivel(juego.nivel_actual)
                    juego.game_over = False

    juego.actualizar()
    juego.dibujar()

pygame.quit()