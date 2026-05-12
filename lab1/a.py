import pygame
import math
import sys
import tkinter as tk


def start_pygame():

    x1 = int(entry_x1.get())
    y1 = int(entry_y1.get())
    x2 = int(entry_x2.get())
    y2 = int(entry_y2.get())
    angle = int(entry_angle.get())

    root.destroy()

    pygame.init()

    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Line Rotation")

    screen.fill((0, 0, 0))
    pygame.display.flip()

    cell_size = 10

    def draw_pixel(x, y, color):

        rect = pygame.Rect(x * cell_size, y * cell_size, cell_size, cell_size)
        pygame.draw.rect(screen, color, rect)
        return True


    def draw_line(x1, y1, x2, y2, color):
        #print(f"Рисуем линию: ({x1},{y1}) -> ({x2},{y2})")

        x1 = max(0, min(x1, 79))
        y1 = max(0, min(y1, 59))
        x2 = max(0, min(x2, 79))
        y2 = max(0, min(y2, 59))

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

        #print(f"Нарисовано пикселей: {pixels}")
        return pixels

    def rotate_line(x1, y1, x2, y2, angle, color):
        cx = (x1 + x2) / 2
        cy = (y1 + y2) / 2

        rad = angle * math.pi / 180
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)

        x1_new = round(cx + (x1 - cx) * cos_a - (y1 - cy) * sin_a)
        y1_new = round(cy + (x1 - cx) * sin_a + (y1 - cy) * cos_a)
        x2_new = round(cx + (x2 - cx) * cos_a - (y2 - cy) * sin_a)
        y2_new = round(cy + (x2 - cx) * sin_a + (y2 - cy) * cos_a)

        #print(f"Повернутая линия: ({x1_new},{y1_new}) -> ({x2_new},{y2_new})")
        return draw_line(x1_new, y1_new, x2_new, y2_new, color)

    #print("\nРисуем сетку...")
    grid_color = (40, 40, 40)
    for x in range(0, 801, cell_size):
        pygame.draw.line(screen, grid_color, (x, 0), (x, 600))
    for y in range(0, 601, cell_size):
        pygame.draw.line(screen, grid_color, (0, y), (800, y))

    pygame.display.flip()

    #print("\nРисуем исходную линию...")
    draw_line(x1, y1, x2, y2, (255, 255, 255))

    #print("\nРисуем повернутую линию...")
    rotate_line(x1, y1, x2, y2, angle, (100, 100, 100))

    pygame.display.flip()

    #print("\nГотово! Окно должно отображать линии.")
    #print("Закройте окно для выхода.")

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
root.geometry("400x350")
root.resizable(False, False)

title_label = tk.Label(root, text="Поворот отрезка")
title_label.pack(pady=10)

frame_coords = tk.LabelFrame(root, text="Координаты отрезка", padx=10, pady=10)
frame_coords.pack(pady=10, padx=20, fill="both")

# Первая точка
tk.Label(frame_coords, text="Точка 1:").grid(row=0, column=0, sticky="w", pady=5)
tk.Label(frame_coords, text="x1:").grid(row=1, column=0, sticky="w")
entry_x1 = tk.Entry(frame_coords, width=10)
entry_x1.grid(row=1, column=1, padx=5)
entry_x1.insert(0, "10")

tk.Label(frame_coords, text="y1:").grid(row=1, column=2, sticky="w", padx=(10, 0))
entry_y1 = tk.Entry(frame_coords, width=10)
entry_y1.grid(row=1, column=3, padx=5)
entry_y1.insert(0, "10")

# Вторая точка
tk.Label(frame_coords, text="Точка 2:").grid(row=2, column=0, sticky="w", pady=(10, 5))
tk.Label(frame_coords, text="x2:").grid(row=3, column=0, sticky="w")
entry_x2 = tk.Entry(frame_coords, width=10)
entry_x2.grid(row=3, column=1, padx=5)
entry_x2.insert(0, "20")

tk.Label(frame_coords, text="y2:").grid(row=3, column=2, sticky="w", padx=(10, 0))
entry_y2 = tk.Entry(frame_coords, width=10)
entry_y2.grid(row=3, column=3, padx=5)
entry_y2.insert(0, "20")

# Рамка для угла
frame_angle = tk.LabelFrame(root, text="Угол поворота", padx=10, pady=10)
frame_angle.pack(pady=10, padx=20, fill="both")

tk.Label(frame_angle, text="Угол (градусы):").pack(side="left", padx=5)
entry_angle = tk.Entry(frame_angle, width=10)
entry_angle.pack(side="left", padx=5)
entry_angle.insert(0, "45")

btn_start = tk.Button(root, text="Нарисовать", command=start_pygame,
                      bg="#4CAF50", fg="white",
                      padx=20, pady=10)
btn_start.pack(pady=20)

info_label = tk.Label(root, text="Диапазон координат: x: 0-79, y: 0-59",
                      font=("Arial", 9), fg="gray")
info_label.pack(side="bottom", pady=10)

root.mainloop()