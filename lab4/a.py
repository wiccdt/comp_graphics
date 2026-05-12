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
    rx, ry = random.randint(20, 100), random.randint(20, 100)
    angles = [random.randint(0, 360) for i in range(n)]
    angles.sort()
    vertexes = []
    for i in range(n):
        x = cx + rx * math.cos(math.radians(angles[i]))
        y = cy + ry * math.sin(math.radians(angles[i]))
        vertexes.append((x, y))

    for i in range(n-1):
        pygame.draw.line(screen, (255, 255, 255), vertexes[i], vertexes[i+1])
        draw_pixel(vertexes[i][0], vertexes[i][1], (255, 0, 0))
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
