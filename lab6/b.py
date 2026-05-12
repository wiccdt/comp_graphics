import pygame
import sys
import math

WIDTH, HEIGHT = 800, 600
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

D = 500


class Point3D:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z


class Edge:
    def __init__(self, start, end):
        self.start = start
        self.end = end


class WireframeModel:
    def __init__(self):
        self.vertices = []
        self.edges = []

    def add_vertex(self, x, y, z):
        self.vertices.append(Point3D(x, y, z))
        return len(self.vertices) - 1

    def add_edge(self, i, j):
        self.edges.append(Edge(i, j))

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

    def project_perspective(self, point):
        if (D + point.z) == 0:
            return (WIDTH // 2, HEIGHT // 2)
        factor = D / (D + point.z)
        x_proj = point.x * factor + WIDTH // 2
        y_proj = -point.y * factor + HEIGHT // 2
        return (int(x_proj), int(y_proj))

    def draw(self, screen):
        for edge in self.edges:
            p1 = self.vertices[edge.start]
            p2 = self.vertices[edge.end]
            start_pos = self.project_perspective(p1)
            end_pos = self.project_perspective(p2)
            pygame.draw.line(screen, WHITE, start_pos, end_pos, 2)


def create_pyramid(size=150, height=180):
    pyramid = WireframeModel()
    s = size / 2
    vertices = [
        (-s, -height / 2, -s),  # передняя-левая основания
        (s, -height / 2, -s),  # передняя-правая основания
        (s, -height / 2, s),  # задняя-правая основания
        (-s, -height / 2, s),  # задняя-левая основания
        (0, height / 2, 0)  # вершина
    ]
    idx = []
    for x, y, z in vertices:
        idx.append(pyramid.add_vertex(x, y, z))

    edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
    edges.extend([(4, 0), (4, 1), (4, 2), (4, 3)])

    for i, j in edges:
        pyramid.add_edge(i, j)
    return pyramid


def create_cylinder(radius=80, height=180, segments=12):
    cylinder = WireframeModel()
    vertices = []

    for i in range(segments):
        angle = 2 * math.pi * i / segments
        x = radius * math.cos(angle)
        z = radius * math.sin(angle)
        vertices.append((x, -height / 2, z))
        vertices.append((x, height / 2, z))

    idx = []
    for x, y, z in vertices:
        idx.append(cylinder.add_vertex(x, y, z))

    for i in range(segments):
        # Нижнее кольцо
        cylinder.add_edge(i * 2, ((i + 1) % segments) * 2)
        # Верхнее кольцо
        cylinder.add_edge(i * 2 + 1, ((i + 1) % segments) * 2 + 1)
        # Вертикальные рёбра
        cylinder.add_edge(i * 2, i * 2 + 1)

    return cylinder


def create_cone(radius=90, height=200, segments=12):
    cone = WireframeModel()
    vertices = []

    # Вершина конуса
    vertices.append((0, height / 2, 0))

    # Точки основания
    for i in range(segments):
        angle = 2 * math.pi * i / segments
        x = radius * math.cos(angle)
        z = radius * math.sin(angle)
        vertices.append((x, -height / 2, z))

    idx = []
    for x, y, z in vertices:
        idx.append(cone.add_vertex(x, y, z))

    # Рёбра основания (многоугольник)
    for i in range(segments):
        cone.add_edge(i + 1, ((i + 1) % segments) + 1)
        # Боковые рёбра (от вершины к точкам основания)
        cone.add_edge(0, i + 1)

    return cone


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()

    pyramid = create_pyramid(120, 160)
    cylinder = create_cylinder(70, 160, 12)
    cone = create_cone(80, 180, 12)

    for v in pyramid.vertices:
        v.x -= 180
    for v in cylinder.vertices:
        v.x += 0
    for v in cone.vertices:
        v.x += 180

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        screen.fill(BLACK)

        pyramid.rotate_x(0.2)
        pyramid.rotate_y(0.3)

        cylinder.rotate_x(0.2)
        cylinder.rotate_y(0.3)

        cone.rotate_x(0.2)
        cone.rotate_y(0.3)

        pyramid.draw(screen)
        cylinder.draw(screen)
        cone.draw(screen)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()