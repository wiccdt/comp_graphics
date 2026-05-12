import pygame
import sys
import math

# Константы
WIDTH, HEIGHT = 800, 600
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 50, 255)

# Параметры перспективы (настраиваемое фокусное расстояние)
D = 600  # Фокусное расстояние (можно менять)


class Point3D:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z


class Face:
    def __init__(self, vertices, color):
        self.vertices = vertices  # список индексов вершин
        self.color = color  # цвет грани


class WireframeModel:
    def __init__(self):
        self.vertices = []
        self.faces = []

    def add_vertex(self, x, y, z):
        self.vertices.append(Point3D(x, y, z))
        return len(self.vertices) - 1

    def add_face(self, vertex_indices, color):
        self.faces.append(Face(vertex_indices, color))

    def rotate_x(self, angle):
        rad = math.radians(angle)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)
        for v in self.vertices:
            y = v.y * cos_a - v.z * sin_a
            z = v.y * sin_a + v.z * cos_a
            v.y, v.z = y, z

    def rotate_y(self, angle):
        rad = math.radians(angle)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)
        for v in self.vertices:
            x = v.x * cos_a - v.z * sin_a
            z = v.x * sin_a + v.z * cos_a
            v.x, v.z = x, z

    def rotate_z(self, angle):
        rad = math.radians(angle)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)
        for v in self.vertices:
            x = v.x * cos_a - v.y * sin_a
            y = v.x * sin_a + v.y * cos_a
            v.x, v.y = x, y

    def project_perspective(self, point):
        """Перспективная проекция с настраиваемым D"""
        if (D + point.z) == 0:
            return (WIDTH // 2, HEIGHT // 2)
        factor = D / (D + point.z)
        x_proj = point.x * factor + WIDTH // 2
        y_proj = -point.y * factor + HEIGHT // 2
        return (int(x_proj), int(y_proj))

    def get_face_center_z(self, face):
        """Вычисление средней Z-координаты грани (для z-буфера)"""
        z_sum = 0
        for idx in face.vertices:
            z_sum += self.vertices[idx].z
        return z_sum / len(face.vertices)

    def draw_with_z_buffer(self, screen):
        """Отрисовка с удалением невидимых граней через z-буфер"""

        # Вычисляем для каждой грани её глубину (среднюю Z)
        face_depth = []
        for i, face in enumerate(self.faces):
            z_center = self.get_face_center_z(face)
            face_depth.append((i, z_center))

        # Сортируем грани по глубине (от дальних к ближним)
        # Чем меньше Z (дальше от камеры), тем раньше рисуем
        face_depth.sort(key=lambda x: x[1], reverse=False)

        # Рисуем грани от дальних к ближним (алгоритм художника)
        for face_idx, depth in face_depth:
            face = self.faces[face_idx]

            # Проецируем все вершины грани на экран
            projected_points = []
            for v_idx in face.vertices:
                point = self.vertices[v_idx]
                proj = self.project_perspective(point)
                projected_points.append(proj)

            # Рисуем закрашенную грань
            if len(projected_points) >= 3:
                pygame.draw.polygon(screen, face.color, projected_points, 0)
                # Рисуем контуры граней (чтобы проволочная модель просматривалась)
                pygame.draw.polygon(screen, WHITE, projected_points, 1)


def create_sphere(radius=120, segments=12):
    """Сфера, аппроксимированная множеством граней (как глобус)"""
    sphere = WireframeModel()

    # Генерация вершин: широта и долгота
    vertices = []

    # Северный полюс (верх)
    vertices.append((0, radius, 0))

    # Широтные слои (без полюсов)
    for i in range(1, segments):
        phi = math.pi * i / segments  # угол от полюса до полюса
        y = radius * math.cos(phi)
        r = radius * math.sin(phi)  # радиус на этой широте

        # Долготные точки
        for j in range(segments):
            theta = 2 * math.pi * j / segments
            x = r * math.cos(theta)
            z = r * math.sin(theta)
            vertices.append((x, y, z))

    # Южный полюс (низ)
    vertices.append((0, -radius, 0))

    # Добавляем вершины в модель
    idx = []
    for x, y, z in vertices:
        idx.append(sphere.add_vertex(x, y, z))

    # Создаём грани (треугольники)
    # 1. Треугольники от северного полюса к первому слою
    north_pole = 0
    first_layer_start = 1
    for j in range(segments):
        j_next = (j + 1) % segments
        v1 = first_layer_start + j
        v2 = first_layer_start + j_next
        sphere.add_face([north_pole, v1, v2], GREEN)

    # 2. Треугольники между слоями (четырёхугольники разбиваем на 2 треугольника)
    for layer in range(segments - 2):
        layer_start = 1 + layer * segments
        next_layer_start = 1 + (layer + 1) * segments

        for j in range(segments):
            j_next = (j + 1) % segments

            # Первый треугольник четырёхугольника
            v1 = layer_start + j
            v2 = layer_start + j_next
            v3 = next_layer_start + j
            sphere.add_face([v1, v2, v3], RED)

            # Второй треугольник четырёхугольника
            v4 = next_layer_start + j_next
            sphere.add_face([v2, v3, v4], RED)

    # 3. Треугольники от южного полюса к последнему слою
    south_pole = len(vertices) - 1
    last_layer_start = 1 + (segments - 2) * segments

    for j in range(segments):
        j_next = (j + 1) % segments
        v1 = last_layer_start + j
        v2 = last_layer_start + j_next
        sphere.add_face([v1, v2, south_pole], GREEN)

    return sphere


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Задание 6В: Сфера - Перспективная проекция, Z-буфер, настраиваемое фокусное расстояние")
    clock = pygame.time.Clock()

    # Создаём сферу (12 сегментов = 12x12 граней = 288 треугольников)
    sphere = create_sphere(140, 16)

    # Отображаем текущее фокусное расстояние
    font = pygame.font.Font(None, 24)

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                # Управление фокусным расстоянием
                elif event.key == pygame.K_UP:
                    global D
                    D += 50
                elif event.key == pygame.K_DOWN:
                    D = max(100, D - 50)

        screen.fill(BLACK)

        # Вращаем сферу вокруг двух осей
        sphere.rotate_x(0.3)
        sphere.rotate_y(0.4)

        # Рисуем с удалением невидимых граней
        sphere.draw_with_z_buffer(screen)

        # Отображаем информацию
        info_text = font.render(f"Focal distance (D): {D}   (UP/DOWN to change)", True, WHITE)
        screen.blit(info_text, (10, 10))

        info_text2 = font.render(f"Z-Buffer OFF: drawing faces back-to-front (painter's algorithm)", True, WHITE)
        screen.blit(info_text2, (10, 35))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()