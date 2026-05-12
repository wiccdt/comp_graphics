import pygame
import math
import sys


def start_pygame():
    pygame.init()
    screen = pygame.display.set_mode((1000, 800))

    cell_size = 3

    def draw_pixel(x, y, color):
        rect = pygame.Rect(x * cell_size, y * cell_size, cell_size, cell_size)
        pygame.draw.rect(screen, color, rect)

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

    def draw_line_clipped(x1, y1, x2, y2, color, x_min, y_min, x_max, y_max):

        x1c, y1c, x2c, y2c, visible = liang_barsky_clip(
            x1, y1, x2, y2, x_min, y_min, x_max, y_max
        )

        if not visible:
            return

        x1c, y1c = int(round(x1c)), int(round(y1c))
        x2c, y2c = int(round(x2c)), int(round(y2c))

        if x1c == x2c and y1c == y2c:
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

    def draw_rectangle(cx, cy, size, angle_deg, color, x_min, y_min, x_max, y_max):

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
            x_rot = x * cos_a - y * sin_a
            y_rot = x * sin_a + y * cos_a
            rotated_corners.append((cx + x_rot, cy + y_rot))

        for i in range(4):
            x1, y1 = rotated_corners[i]
            x2, y2 = rotated_corners[(i + 1) % 4]
            draw_line_clipped(x1, y1, x2, y2, color, x_min, y_min, x_max, y_max)

    def draw_all_rectangles(cx, cy, angle_deg, color, x_min, y_min, x_max, y_max):
        for size in range(8, 128, 6):
            draw_rectangle(cx, cy, size, angle_deg, color, x_min, y_min, x_max, y_max)

    def draw_background(x_min, y_min, x_max, y_max):
        screen.fill((0, 0, 0))

        for x in range(0, 1001, cell_size):
            pygame.draw.line(screen, (40, 40, 40), (x, 0), (x, 800))
        for y in range(0, 801, cell_size):
            pygame.draw.line(screen, (40, 40, 40), (0, y), (1000, y))

        border = [(x_min, y_min), (x_max, y_min), (x_max, y_max), (x_min, y_max)]
        for i in range(4):
            x1, y1 = border[i]
            x2, y2 = border[(i + 1) % 4]
            pygame.draw.line(screen, (100, 100, 100),
                             (x1 * cell_size, y1 * cell_size),
                             (x2 * cell_size, y2 * cell_size), 2)

    x_min = 9
    x_max = 90
    y_min = 7
    y_max = 70

    draw_background(x_min * cell_size, y_min * cell_size, x_max * cell_size, y_max * cell_size)
    pygame.display.flip()

    center_x = 50
    center_y = 40
    current_angle = 0

    running = True
    clock = pygame.time.Clock()


    while running:
        mouse_x, mouse_y = pygame.mouse.get_pos()

        mouse_cx = mouse_x // cell_size
        mouse_cy = mouse_y // cell_size

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                center_x = mouse_cx
                center_y = mouse_cy

                draw_background(x_min * cell_size, y_min * cell_size, x_max * cell_size, y_max * cell_size)
                draw_all_rectangles(center_x, center_y, current_angle, (255, 255, 255),
                                    x_min * cell_size, y_min * cell_size, x_max * cell_size, y_max * cell_size)
                draw_pixel(center_x, center_y, (255, 0, 0))
                pygame.display.flip()


        new_angle = (mouse_x * 360) // 900

        if new_angle != current_angle:
            current_angle = new_angle

            draw_background(x_min * cell_size, y_min * cell_size, x_max * cell_size, y_max * cell_size)
            draw_all_rectangles(center_x, center_y, current_angle, (255, 255, 255),
                                x_min * cell_size, y_min * cell_size, x_max * cell_size, y_max * cell_size)
            draw_pixel(center_x, center_y, (255, 0, 0))
            pygame.display.flip()

        clock.tick(60)

    pygame.quit()
    sys.exit()


start_pygame()