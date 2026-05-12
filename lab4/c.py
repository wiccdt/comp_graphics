import pygame
import random
import math
import numpy as np
pygame.init()
screen = pygame.display.set_mode((800, 600))
n = 13
def draw_pixel(x, y, color):
    rect = pygame.Rect(x, y, 3, 3)
    pygame.draw.rect(screen, color, rect)

def generate_polygon(cx, cy):
    r0 = random.randint(10, 30)
    R = random.randint(100, 150)
    turns = random.uniform(4, 8)

    radians = np.linspace(0, 2 * np.pi * turns, n)

    vertexes = []
    for t in range(n):
        r = r0 + (R - r0) * (radians[t] / (2 * np.pi * turns))
        x = cx + r * math.cos(radians[t])
        y = cy + r * math.sin(radians[t])
        vertexes.append((x, y))
    print(vertexes)
    #random.shuffle(vertexes)
    for i in range(n-1):
        pygame.draw.line(screen, (255, 255, 255), vertexes[i], vertexes[i+1])
    pygame.draw.line(screen, (255, 255, 255), vertexes[0], vertexes[n-1])

running = True

while running:
    mouse_x, mouse_y = pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            generate_polygon(mouse_x, mouse_y)
            draw_pixel(mouse_x, mouse_y, (255, 0, 0))
            pygame.display.flip()
pygame.quit()
