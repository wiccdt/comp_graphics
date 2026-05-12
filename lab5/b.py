import pygame
import time
import random  # добавил для цветов треугольников

pygame.init()
screen = pygame.display.set_mode((800, 600))
n = 13


def draw_pixel(x, y, color):
    rect = pygame.Rect(x, y, 3, 3)
    pygame.draw.rect(screen, color, rect)


def orient(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def check_polygon(vertexes):
    n = len(vertexes)
    if n < 3:
        return False

    # 1. Проверка на самопересечения
    for i in range(n):
        x1, y1 = vertexes[i]
        x2, y2 = vertexes[(i + 1) % n]

        for j in range(i + 2, n):
            # Пропускаем соседние рёбра
            if j == (i - 1) % n or (j + 1) % n == i:
                continue

            x3, y3 = vertexes[j]
            x4, y4 = vertexes[(j + 1) % n]

            # Проверка пересечения
            o1 = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)
            o2 = (x2 - x1) * (y4 - y1) - (y2 - y1) * (x4 - x1)
            o3 = (x4 - x3) * (y1 - y3) - (y4 - y3) * (x1 - x3)
            o4 = (x4 - x3) * (y2 - y3) - (y4 - y3) * (x2 - x3)

            if o1 * o2 <= 0 and o3 * o4 <= 0:
                return False

    changes = 0
    for i in range(n):
        x1 = vertexes[i][0]
        x2 = vertexes[(i + 1) % n][0]
        dx = x2 - x1

        if abs(dx) < 0.1:
            continue

        x0 = vertexes[(i - 1) % n][0]
        prev_dx = x1 - x0

        if prev_dx * dx < 0:
            changes += 1

    return changes <= 2


def is_point_in_triangle(p, a, b, c):

    def sign(ax, ay, bx, by, cx, cy):
        return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)

    px, py = p
    ax, ay = a
    bx, by = b
    cx, cy = c

    s1 = sign(ax, ay, bx, by, px, py)
    s2 = sign(bx, by, cx, cy, px, py)
    s3 = sign(cx, cy, ax, ay, px, py)

    if s1 == 0 or s2 == 0 or s3 == 0:
        return False

    return (s1 > 0 and s2 > 0 and s3 > 0) or (s1 < 0 and s2 < 0 and s3 < 0)


def is_convex(prev, curr, next, ccw):
    x1, y1 = prev
    x2, y2 = curr
    x3, y3 = next

    cross = (x1 - x2) * (y3 - y2) - (y1 - y2) * (x3 - x2)

    if ccw:  # против часовой стрелки
        return cross < 0
    else:  # по часовой стрелке
        return cross > 0


def is_ear(vertexes, i, ccw):
    n = len(vertexes)
    prev = vertexes[(i - 1) % n]
    curr = vertexes[i]
    nxt = vertexes[(i + 1) % n]

    if not is_convex(prev, curr, nxt, ccw):
        return False

    for j in range(n):
        if j == i or j == (i - 1) % n or j == (i + 1) % n:
            continue
        if is_point_in_triangle(vertexes[j], prev, curr, nxt):
            return False

    return True


def ear_clipping(vertexes):
    if len(vertexes) < 3:
        return []

    verts = vertexes.copy()
    triangles = []

    area = 0
    for i in range(len(verts)):
        x1, y1 = verts[i]
        x2, y2 = verts[(i + 1) % len(verts)]
        area += x1 * y2 - x2 * y1
    ccw = area > 0

    while len(verts) > 3:
        ear_found = False
        for i in range(len(verts)):
            if is_ear(verts, i, ccw):
                prev = verts[(i - 1) % len(verts)]
                curr = verts[i]
                nxt = verts[(i + 1) % len(verts)]
                triangles.append((prev, curr, nxt))
                verts.pop(i)
                ear_found = True
                break
        if not ear_found:
            break

    if len(verts) == 3:
        triangles.append((verts[0], verts[1], verts[2]))

    return triangles


def draw_triangle(triangle, color):
    pygame.draw.polygon(screen, color, triangle)


running = True
drawing = True
vertexes = []
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if drawing:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                if len(vertexes) != 0 and abs(vertexes[0][0] - mouse_x) < 5 and abs(vertexes[0][1] - mouse_y) < 5:
                    drawing = False
                    if check_polygon(vertexes):
                        triangles = ear_clipping(vertexes)
                        for tri in triangles:
                            color = (random.randint(100, 255), random.randint(100, 255), random.randint(100, 255))
                            draw_triangle(tri, color)
                        pygame.display.flip()
                    else:
                        pygame.draw.polygon(screen, (255, 255, 255), vertexes, 1)
                        pygame.display.flip()
                        time.sleep(3)
                        vertexes = []
                        drawing = True
                        screen.fill((0, 0, 0))
                    pygame.display.flip()
                else:
                    vertexes.append((mouse_x, mouse_y))
                    draw_pixel(mouse_x, mouse_y, (255, 0, 0))
                    pygame.display.flip()

pygame.quit()