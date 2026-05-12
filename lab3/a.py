import math
import pygame

pygame.init()
screen = pygame.display.set_mode((800, 600))

DEPTH = 10
WHITE = (255, 255, 255)


def draw_square(p1, p2, depth):
    if depth == 0:
        return

    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]

    nx = dy
    ny = -dx

    p3 = (p1[0] + nx, p1[1] + ny)
    p4 = (p2[0] + nx, p2[1] + ny)

    pygame.draw.polygon(screen, WHITE, [p1, p2, p4, p3], 0)

    mid = (
        (p3[0] + p4[0]) / 2 + nx * 0.5,
        (p3[1] + p4[1]) / 2 + ny * 0.5,
    )

    draw_square(p3, mid, depth - 1)
    draw_square(mid, p4, depth - 1)


screen.fill((0, 0, 0))
draw_square((350, 560), (450, 560), DEPTH)
pygame.display.flip()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

pygame.quit()