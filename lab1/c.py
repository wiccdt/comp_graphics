import pygame
import math
import sys

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Вращение звезды с антиалиасингом")
clock = pygame.time.Clock()

cell_size = 10
WIDTH = 800 // cell_size  # 80
HEIGHT = 600 // cell_size  # 60

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)

star_vertices = None
center = None
current_angle = 0
rotating = False
last_click = 0


def draw_pixel_antialiased(x, y, brightness):
    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        color_value = int(255 * brightness)
        color = (color_value, color_value, color_value)
        rect = pygame.Rect(x * cell_size, y * cell_size, cell_size, cell_size)
        pygame.draw.rect(screen, color, rect)
        return True
    return False


def draw_line_wu(x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1

    if abs(dx) > abs(dy):
        if x1 > x2:
            x1, x2 = x2, x1
            y1, y2 = y2, y1
            dx = x2 - x1
            dy = y2 - y1

        gradient = dy / dx if dx != 0 else 0
        y = y1
        for x in range(x1, x2 + 1):
            y_int = int(y)
            y_frac = y - y_int

            brightness_low = 1 - y_frac
            brightness_high = y_frac

            draw_pixel_antialiased(x, y_int, brightness_low)
            draw_pixel_antialiased(x, y_int + 1, brightness_high)

            y += gradient
    else:
        if y1 > y2:
            x1, x2 = x2, x1
            y1, y2 = y2, y1
            dx = x2 - x1
            dy = y2 - y1

        gradient = dx / dy if dy != 0 else 0
        x = x1
        for y in range(y1, y2 + 1):
            x_int = int(x)
            x_frac = x - x_int

            brightness_left = 1 - x_frac
            brightness_right = x_frac

            draw_pixel_antialiased(x_int, y, brightness_left)
            draw_pixel_antialiased(x_int + 1, y, brightness_right)

            x += gradient


def draw_polygon_wu(vertices):
    if not vertices or len(vertices) < 2:
        return

    for i in range(len(vertices)):
        x1, y1 = vertices[i]
        x2, y2 = vertices[(i + 1) % len(vertices)]
        draw_line_wu(x1, y1, x2, y2)



def create_star(cx, cy, radius_outer=12, radius_inner=5, points=5):
    vertices = []
    angle_step = 2 * math.pi / (points * 2)

    for i in range(points * 2):
        if i % 2 == 0:
            r = radius_outer
        else:
            r = radius_inner

        angle = i * angle_step - math.pi / 2
        x = cx + r * math.cos(angle)
        y = cy + r * math.sin(angle)
        vertices.append((round(x), round(y)))

    return vertices

def rotate_vertices(vertices, cx, cy, angle_deg):
    rad = angle_deg * math.pi / 180
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)

    rotated = []
    for x, y in vertices:
        x_new = round(cx + (x - cx) * cos_a - (y - cy) * sin_a)
        y_new = round(cy + (x - cx) * sin_a + (y - cy) * cos_a)
        rotated.append((x_new, y_new))

    return rotated



def draw_grid():
    grid_color = (30, 30, 30)
    for x in range(0, 801, cell_size):
        pygame.draw.line(screen, grid_color, (x, 0), (x, 600))
    for y in range(0, 601, cell_size):
        pygame.draw.line(screen, grid_color, (0, y), (800, y))


def main():
    global star_vertices, center, current_angle, rotating, last_click

    screen.fill(BLACK)
    draw_grid()
    pygame.display.flip()

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = event.pos
                x = mouse_x // cell_size
                y = mouse_y // cell_size

                if last_click == 0:
                    star_vertices = create_star(x, y)
                    last_click = 1

                    screen.fill(BLACK)
                    draw_grid()
                    draw_polygon_wu(star_vertices)
                    pygame.display.flip()

                elif last_click == 1:
                    center = (x, y)
                    rotating = True
                    current_angle = 0
                    last_click = 2

                    rect = pygame.Rect(x * cell_size, y * cell_size, cell_size, cell_size)
                    pygame.draw.rect(screen, RED, rect)
                    pygame.display.flip()

        if rotating and star_vertices and center:
            current_angle = (current_angle + 2) % 360

            rotated_star = rotate_vertices(star_vertices, center[0], center[1], current_angle)

            screen.fill(BLACK)
            draw_grid()
            draw_polygon_wu(rotated_star)

            rect = pygame.Rect(center[0] * cell_size, center[1] * cell_size, cell_size, cell_size)
            pygame.draw.rect(screen, RED, rect)

            pygame.display.flip()

        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()