import pygame
import math
import sys
import random


def start_pygame():
    pygame.init()
    screen = pygame.display.set_mode((900, 700))

    cell_size = 3

    x_min = 9 * cell_size
    x_max = 90 * cell_size
    y_min = 7 * cell_size
    y_max = 70 * cell_size

    rectangles = []

    def liang_barsky_clip(x1, y1, x2, y2, x_min, y_min, x_max, y_max):
        dx = x2 - x1
        dy = y2 - y1

        t0 = 0.0
        t1 = 1.0

        p = -dx
        q = x1 - x_min
        if p == 0:
            if q < 0:
                return (0, 0, 0, 0, False)
        else:
            t = q / p
            if p < 0:
                if t > t0:
                    t0 = t
            else:
                if t < t1:
                    t1 = t

        p = dx
        q = x_max - x1
        if p == 0:
            if q < 0:
                return (0, 0, 0, 0, False)
        else:
            t = q / p
            if p < 0:
                if t > t0:
                    t0 = t
            else:
                if t < t1:
                    t1 = t

        p = -dy
        q = y1 - y_min
        if p == 0:
            if q < 0:
                return (0, 0, 0, 0, False)
        else:
            t = q / p
            if p < 0:
                if t > t0:
                    t0 = t
            else:
                if t < t1:
                    t1 = t

        p = dy
        q = y_max - y1
        if p == 0:
            if q < 0:
                return (0, 0, 0, 0, False)
        else:
            t = q / p
            if p < 0:
                if t > t0:
                    t0 = t
            else:
                if t < t1:
                    t1 = t

        if t0 > t1:
            return (0, 0, 0, 0, False)

        x1_new = x1 + t0 * dx
        y1_new = y1 + t0 * dy
        x2_new = x1 + t1 * dx
        y2_new = y1 + t1 * dy

        return (x1_new, y1_new, x2_new, y2_new, True)

    def draw_pixel(x, y, color):
        rect = pygame.Rect(x * cell_size, y * cell_size, cell_size, cell_size)
        pygame.draw.rect(screen, color, rect)

    def draw_line_clipped(x1, y1, x2, y2, color):
        x1c, y1c, x2c, y2c, visible = liang_barsky_clip(
            x1, y1, x2, y2, x_min, y_min, x_max, y_max
        )

        if not visible:
            return

        x1c, y1c = int(round(x1c)), int(round(y1c))
        x2c, y2c = int(round(x2c)), int(round(y2c))

        if x1c == x2c and y1c == y2c:
            if x_min <= x1c <= x_max and y_min <= y1c <= y_max:
                draw_pixel(x1c, y1c, color)
            return

        dx = abs(x2c - x1c)
        dy = abs(y2c - y1c)
        sx = 1 if x1c < x2c else -1
        sy = 1 if y1c < y2c else -1
        err = dx - dy

        x, y = x1c, y1c
        while True:
            if x_min <= x <= x_max and y_min <= y <= y_max:
                draw_pixel(x, y, color)

            if x == x2c and y == y2c:
                break

            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def draw_filled_rectangle(cx, cy, size, angle_deg, fill_color):
        angle_rad = math.radians(angle_deg)
        cos_a = math.cos(angle_rad)
        sin_a = math.sin(angle_rad)

        half = size // 2

        for x in range(x_min, x_max + 1):
            for y in range(y_min, y_max + 1):
                dx = x - cx
                dy = y - cy

                local_x = dx * cos_a + dy * sin_a
                local_y = -dx * sin_a + dy * cos_a

                if -half <= local_x <= half and -half <= local_y <= half:
                    draw_pixel(x, y, fill_color)

    def draw_rectangle_outline(cx, cy, size, angle_deg, line_color):
        angle_rad = math.radians(angle_deg)
        cos_a = math.cos(angle_rad)
        sin_a = math.sin(angle_rad)

        half = size // 2
        corners = [
            (-half, -half),
            (half, -half),
            (half, half),
            (-half, half)
        ]

        rotated_corners = []
        for x, y in corners:
            x_rot = cx + (x * cos_a - y * sin_a)
            y_rot = cy + (x * sin_a + y * cos_a)
            rotated_corners.append((x_rot, y_rot))

        for i in range(4):
            x1, y1 = rotated_corners[i]
            x2, y2 = rotated_corners[(i + 1) % 4]
            draw_line_clipped(x1, y1, x2, y2, line_color)

    def generate_random_rectangle(center_x, center_y):
        size = random.randint(10, 70)

        angle = random.randint(0, 360)

        color = (random.randint(100, 255),
                 random.randint(100, 255),
                 random.randint(100, 255))

        return (center_x, center_y, size, angle, color)

    def draw_background():
        screen.fill((0, 0, 0))

        for x in range(0, 901, cell_size):
            pygame.draw.line(screen, (40, 40, 40), (x, 0), (x, 700))
        for y in range(0, 701, cell_size):
            pygame.draw.line(screen, (40, 40, 40), (0, y), (900, y))

        pygame.draw.rect(screen, (100, 100, 100),
                         ((x_min - 1) * cell_size, (y_min - 1) * cell_size,
                          (x_max - x_min + 3) * cell_size, (y_max - y_min + 3) * cell_size), 2)

    def draw_all_rectangles():
        for cx, cy, size, angle, color in rectangles:
            draw_filled_rectangle(cx, cy, size, angle, color)
            draw_rectangle_outline(cx, cy, size, angle, (255, 255, 255))

    draw_background()
    pygame.display.flip()

    running = True
    clock = pygame.time.Clock()

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = event.pos
                cx = mouse_x // cell_size
                cy = mouse_y // cell_size

                new_rect = generate_random_rectangle(cx, cy)
                rectangles.append(new_rect)

                draw_background()
                draw_all_rectangles()

                draw_pixel(cx, cy, (255, 0, 0))

                pygame.display.flip()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        clock.tick(60)

    pygame.quit()
    sys.exit()


start_pygame()