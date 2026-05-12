import pygame
import sys
import math

WIDTH, HEIGHT = 800, 600
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)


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

    def rotate_y(self, angle):
        rad = math.radians(angle)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)
        for v in self.vertices:
            x = v.x * cos_a - v.z * sin_a
            z = v.x * sin_a + v.z * cos_a
            v.x, v.z = x, z

    def project_orthographic(self, point):
        x_proj = point.x + WIDTH // 2
        y_proj = -point.y + HEIGHT // 2
        return (int(x_proj), int(y_proj))

    def draw(self, screen):
        for edge in self.edges:
            p1 = self.vertices[edge.start]
            p2 = self.vertices[edge.end]
            start_pos = self.project_orthographic(p1)
            end_pos = self.project_orthographic(p2)
            pygame.draw.line(screen, WHITE, start_pos, end_pos, 2)


def create_cube(size=150):
    cube = WireframeModel()
    s = size / 2
    v = [
        (-s, -s, -s), (s, -s, -s), (s, -s, s), (-s, -s, s),  # нижние
        (-s, s, -s), (s, s, -s), (s, s, s), (-s, s, s)  # верхние
    ]
    idx = []
    for x, y, z in v:
        idx.append(cube.add_vertex(x, y, z))

    edges = [
        (0, 1), (1, 2), (2, 3), (3, 0),  # нижняя грань
        (4, 5), (5, 6), (6, 7), (7, 4),  # верхняя грань
        (0, 4), (1, 5), (2, 6), (3, 7)  # боковые рёбра
    ]
    for i, j in edges:
        cube.add_edge(i, j)
    return cube


def create_octahedron(size=150):
    octa = WireframeModel()
    s = size / 2
    vertices = [
        (0, 0, -s),  # нижняя
        (s, 0, 0),  # +X
        (0, s, 0),  # +Y
        (-s, 0, 0),  # -X
        (0, -s, 0),  # -Y
        (0, 0, s)  # верхняя
    ]
    idx = []
    for x, y, z in vertices:
        idx.append(octa.add_vertex(x, y, z))

    edges = [
        (0, 1), (0, 2), (0, 3), (0, 4),  # от нижней вершины
        (5, 1), (5, 2), (5, 3), (5, 4),  # от верхней вершины
        (1, 2), (2, 3), (3, 4), (4, 1)  # экваториальное кольцо
    ]
    for i, j in edges:
        octa.add_edge(i, j)
    return octa


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()

    cube = create_cube(140)
    octa = create_octahedron(140)

    for v in cube.vertices:
        v.x -= 100
    for v in octa.vertices:
        v.x += 100

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        screen.fill(BLACK)
        cube.rotate_y(0.5)
        octa.rotate_y(0.5)

        cube.draw(screen)
        octa.draw(screen)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()