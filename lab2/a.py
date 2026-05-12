import pygame
import sys


def start_pygame():
    pygame.init()
    screen = pygame.display.set_mode((1000, 800))

    cell_size = 3

    def draw_pixel(x, y, color):
        rect = pygame.Rect(x * cell_size, y * cell_size, cell_size, cell_size)
        pygame.draw.rect(screen, color, rect)

    def draw_rects(cx, cy, color):
        for i in range(2, 43, 2):
            rect = ((cx - i, cy + i), (cx + i, cy + i), (cx + i, cy - i), (cx - i, cy - i))
            draw_figure(rect, color)

    def draw_line_clipped(point1, point2, color):
        x1, y1 = point1
        x2, y2 = point2

        x_min = 9 * cell_size
        x_max = 90 * cell_size
        y_min = 7 * cell_size
        y_max = 70 * cell_size

        x1c, y1c, x2c, y2c, visible = cohen_sutherland_clip(
            x1, y1, x2, y2, x_min, y_min, x_max, y_max
        )

        if not visible:
            return 0

        x1c, y1c = int(round(x1c)), int(round(y1c))
        x2c, y2c = int(round(x2c)), int(round(y2c))

        if x1c == x2c and y1c == y2c:
            draw_pixel(x1c, y1c, color)

        dx = abs(x2c - x1c)
        dy = abs(y2c - y1c)
        sx = 1 if x1c < x2c else -1
        sy = 1 if y1c < y2c else -1
        err = dx - dy

        x, y = x1c, y1c
        while True:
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

    def draw_figure(edges, color):
        draw_line_clipped((edges[0][0], edges[0][1]), (edges[1][0], edges[1][1]), color)
        draw_line_clipped((edges[1][0], edges[1][1]), (edges[2][0], edges[2][1]), color)
        draw_line_clipped((edges[2][0], edges[2][1]), (edges[3][0], edges[3][1]), color)
        draw_line_clipped((edges[3][0], edges[3][1]), (edges[0][0], edges[0][1]), color)

    def compute_outcode(x, y, x_min, y_min, x_max, y_max):
        code = 0
        if x < x_min:
            code |= 1
        elif x > x_max:
            code |= 2
        if y < y_min:
            code |= 4
        elif y > y_max:
            code |= 8
        return code

    def cohen_sutherland_clip(x1, y1, x2, y2, x_min, y_min, x_max, y_max):
        code1 = compute_outcode(x1, y1, x_min, y_min, x_max, y_max)
        code2 = compute_outcode(x2, y2, x_min, y_min, x_max, y_max)

        while True:
            if (code1 | code2) == 0:
                return (x1, y1, x2, y2, True)
            elif (code1 & code2) != 0:
                return (0, 0, 0, 0, False)

            code_out = code1 if code1 != 0 else code2

            if code_out & 1:
                x = x_min
                y = y1 + (y2 - y1) * (x_min - x1) / (x2 - x1)
            elif code_out & 2:
                x = x_max
                y = y1 + (y2 - y1) * (x_max - x1) / (x2 - x1)
            elif code_out & 4:
                y = y_min
                x = x1 + (x2 - x1) * (y_min - y1) / (y2 - y1)
            elif code_out & 8:
                y = y_max
                x = x1 + (x2 - x1) * (y_max - y1) / (y2 - y1)

            if code_out == code1:
                x1, y1 = x, y
                code1 = compute_outcode(x1, y1, x_min, y_min, x_max, y_max)
            else:
                x2, y2 = x, y
                code2 = compute_outcode(x2, y2, x_min, y_min, x_max, y_max)

    grid_color = (40, 40, 40)

    def draw_background():
        screen.fill((0, 0, 0))
        for x in range(0, 1001, cell_size):
            pygame.draw.line(screen, grid_color, (x, 0), (x, 800))
        for y in range(0, 801, cell_size):
            pygame.draw.line(screen, grid_color, (0, y), (1000, y))
        draw_figure(((9 * cell_size, 7 * cell_size),
                     (9 * cell_size, 70 * cell_size),
                     (90 * cell_size, 70 * cell_size),
                     (90 * cell_size, 7 * cell_size)), (100, 100, 100))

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
                cx = round(mouse_x / cell_size)
                cy = round(mouse_y / cell_size)

                draw_background()

                draw_rects(cx, cy, (255, 255, 255))

                draw_figure(((9 * cell_size, 7 * cell_size),
                             (9 * cell_size, 70 * cell_size),
                             (90 * cell_size, 70 * cell_size),
                             (90 * cell_size, 7 * cell_size)), (150, 150, 150))

                draw_pixel(cx, cy, (255, 0, 0))

                pygame.display.flip()


        clock.tick(60)

    pygame.quit()
    sys.exit()

start_pygame()