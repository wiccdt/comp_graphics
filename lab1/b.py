import pygame
import math
import sys
import tkinter as tk
from itertools import combinations


def start_pygame():

    x1 = int(entry_x1.get())
    y1 = int(entry_y1.get())
    x2 = int(entry_x2.get())
    y2 = int(entry_y2.get())
    x3 = int(entry_x3.get())
    y3 = int(entry_y3.get())
    angle = int(entry_angle.get())

    root.destroy()

    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Line Rotation")

    screen.fill((0, 0, 0))
    pygame.display.flip()

    cell_size = 10

    def draw_pixel(x, y, color):
        if 0 <= x <= 79 and 0 <= y <= 59:
            rect = pygame.Rect(x * cell_size, y * cell_size, cell_size, cell_size)
            pygame.draw.rect(screen, color, rect)
            return True
        return False

    def draw_line(point1, point2, color):
        x1 = max(0, min(point1[0], 79))
        y1 = max(0, min(point1[1], 59))
        x2 = max(0, min(point2[0], 79))
        y2 = max(0, min(point2[1], 59))

        if (x1 == x2 and y1 == y2):
            draw_pixel(x1, y1, color)
            return 1

        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx - dy

        x, y = x1, y1

        pixels = 0
        while True:
            if draw_pixel(x, y, color):
                pixels += 1

            if x == x2 and y == y2:
                break

            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

        return pixels

    def rotate_line(cx, cy, point1, point2, angle, color):

        rad = angle * math.pi / 180
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)

        x1_new = round(cx + (point1[0] - cx) * cos_a - (point1[1] - cy) * sin_a)
        y1_new = round(cy + (point1[0] - cx) * sin_a + (point1[1] - cy) * cos_a)
        x2_new = round(cx + (point2[0] - cx) * cos_a - (point2[1] - cy) * sin_a)
        y2_new = round(cy + (point2[0] - cx) * sin_a + (point2[1] - cy) * cos_a)

        return draw_line((x1_new, y1_new), (x2_new, y2_new), color)

    def draw_figure(edges, color):
        lines = list(combinations(edges, 2))
        for line in lines:
            draw_line(line[0], line[1], color)

    def rotate_figure(cx, cy, edges, angle, color):
        lines = list(combinations(edges, 2))
        for line in lines:
            rotate_line(cx, cy, line[0], line[1], angle, color)

    grid_color = (40, 40, 40)
    for x in range(0, 801, cell_size):
        pygame.draw.line(screen, grid_color, (x, 0), (x, 600))
    for y in range(0, 601, cell_size):
        pygame.draw.line(screen, grid_color, (0, y), (800, y))

    pygame.display.flip()

    draw_figure(((x1, y1), (x2, y2), (x3, y3)), (255, 255, 255))
    pygame.display.flip()

    center = None
    waiting_for_center = True
    while waiting_for_center:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = event.pos
                cx = min(round(mouse_x / cell_size), 79)
                cy = min(round(mouse_y / cell_size), 59)
                center = (cx, cy)
                waiting_for_center = False
                draw_pixel(cx, cy, (255, 0, 0))
                pygame.display.flip()

    rotate_figure(center[0], center[1], ((x1, y1), (x2, y2), (x3, y3)), angle, (100, 100, 100))
    draw_pixel(cx, cy, (255, 0, 0))
    pygame.display.flip()

    running = True
    clock = pygame.time.Clock()

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        clock.tick(60)

    pygame.quit()
    sys.exit()


root = tk.Tk()
root.title("Ввод параметров")
root.geometry("400x450")
root.resizable(False, False)

title_label = tk.Label(root, text="Поворот контура")
title_label.pack(pady=10)

frame_coords = tk.LabelFrame(root, text="Координаты треугольника", padx=10, pady=10)
frame_coords.pack(pady=10, padx=20, fill="both")

# Первая точка
tk.Label(frame_coords, text="Точка 1:").grid(row=0, column=0, sticky="w", pady=5)
tk.Label(frame_coords, text="x1:").grid(row=1, column=0, sticky="w")
entry_x1 = tk.Entry(frame_coords, width=10)
entry_x1.grid(row=1, column=1, padx=5)
entry_x1.insert(0, "15")  # Значение по умолчанию

tk.Label(frame_coords, text="y1:").grid(row=1, column=2, sticky="w", padx=(10, 0))
entry_y1 = tk.Entry(frame_coords, width=10)
entry_y1.grid(row=1, column=3, padx=5)
entry_y1.insert(0, "10")  # Значение по умолчанию

# Вторая точка
tk.Label(frame_coords, text="Точка 2:").grid(row=2, column=0, sticky="w", pady=(10, 5))
tk.Label(frame_coords, text="x2:").grid(row=3, column=0, sticky="w")
entry_x2 = tk.Entry(frame_coords, width=10)
entry_x2.grid(row=3, column=1, padx=5)
entry_x2.insert(0, "20")  # Значение по умолчанию

tk.Label(frame_coords, text="y2:").grid(row=3, column=2, sticky="w", padx=(10, 0))
entry_y2 = tk.Entry(frame_coords, width=10)
entry_y2.grid(row=3, column=3, padx=5)
entry_y2.insert(0, "25")  # Значение по умолчанию

# Третья точка
tk.Label(frame_coords, text="Точка 3:").grid(row=4, column=0, sticky="w", pady=(10, 5))
tk.Label(frame_coords, text="x3:").grid(row=5, column=0, sticky="w")
entry_x3 = tk.Entry(frame_coords, width=10)
entry_x3.grid(row=5, column=1, padx=5)
entry_x3.insert(0, "30")  # Значение по умолчанию

tk.Label(frame_coords, text="y3:").grid(row=5, column=2, sticky="w", padx=(10, 0))
entry_y3 = tk.Entry(frame_coords, width=10)
entry_y3.grid(row=5, column=3, padx=5)
entry_y3.insert(0, "30")  # Значение по умолчанию

# Рамка для угла
frame_angle = tk.LabelFrame(root, text="Угол поворота", padx=10, pady=10)
frame_angle.pack(pady=10, padx=20, fill="both")

tk.Label(frame_angle, text="Угол (градусы):").pack(side="left", padx=5)
entry_angle = tk.Entry(frame_angle, width=10)
entry_angle.pack(side="left", padx=5)
entry_angle.insert(0, "45")  # Значение по умолчанию

# Кнопка запуска
btn_start = tk.Button(root, text="Нарисовать", command=start_pygame,
                      bg="#4CAF50", fg="white",
                      padx=20, pady=10)
btn_start.pack(pady=20)

# Информация о диапазоне
info_label = tk.Label(root, text="Диапазон координат: x: 0-79, y: 0-59",
                      font=("Arial", 9), fg="gray")
info_label.pack(side="bottom", pady=10)

# Запускаем Tkinter
root.mainloop()