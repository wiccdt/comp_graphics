import pygame
import random
import math
pygame.init()
screen = pygame.display.set_mode((800, 600))
n = 13


def draw_pixel(x, y, color):
    rect = pygame.Rect(x, y, 3, 3)
    pygame.draw.rect(screen, color, rect)

def generate_polygon(cx, cy, n):
    r, R = random.randint(20, 50), random.randint(60, 100)
    #offset = random.randint(2, 5)
    step = 2 * math.pi /  n
    angles = [i * step for i in range(n)]
    vertexes = []
    for i in range(n):
        if i % 2 == 0:
            radius = r
        else:
            radius = R
        x = cx + radius * math.cos(angles[i])
        y = cy + radius * math.sin(angles[i])
        vertexes.append((x, y))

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
            generate_polygon(mouse_x, mouse_y, n)
            draw_pixel(mouse_x, mouse_y, (255, 0, 0))
            pygame.display.flip()
pygame.quit()
