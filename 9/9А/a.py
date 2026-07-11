import pygame
import numpy as np
import os

W, H = 600, 600


def load_image(size):
    folder = os.path.dirname(os.path.abspath(__file__))
    surf = pygame.image.load(os.path.join(folder, "lenin.png"))
    surf = pygame.transform.scale(surf, (size, size))
    return pygame.surfarray.array3d(surf).swapaxes(0, 1)


def bilinear_forward(u, v, corners):
    p0, p1, p2, p3 = [np.array(c, dtype=float) for c in corners]
    x = ((1 - u) * (1 - v) * p0[0] +
         u * (1 - v) * p1[0] +
         u * v * p2[0] +
         (1 - u) * v * p3[0])
    y = ((1 - u) * (1 - v) * p0[1] +
         u * (1 - v) * p1[1] +
         u * v * p2[1] +
         (1 - u) * v * p3[1])
    return x, y


def warp_forward(src_img, corners, out_w, out_h):
    out = np.zeros((out_h, out_w, 3), dtype=np.uint8)
    h, w = src_img.shape[:2]

    for v in range(h):
        for u in range(w):
            u_cont = u / (w - 1)
            v_cont = v / (h - 1)

            x, y = bilinear_forward(u_cont, v_cont, corners)

            px = int(round(x))
            py = int(round(y))

            if 0 <= px < out_w and 0 <= py < out_h:
                out[py, px] = src_img[v, u]

    return out


def numpy_to_surface(arr):
    return pygame.surfarray.make_surface(arr.swapaxes(0, 1))


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    font = pygame.font.SysFont(None, 28)

    src = load_image(256)

    shapes = {
        "Трапеция": [
            (200, 100), (400, 100),
            (500, 520), (100, 520),
        ],
        "Ромб": [
            (300, 220), (560, 300),
            (300, 380), (40, 300),
        ],
    }
    shape_names = list(shapes.keys())
    current = 0
    prev = -1
    warped_surf = None

    loading_surf = font.render("Считаю варпинг...", True, (255, 200, 0))

    clock = pygame.time.Clock()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                current = (current + 1) % len(shape_names)

        if current != prev:
            screen.fill((30, 30, 30))
            screen.blit(loading_surf, (W // 2 - 100, H // 2))
            pygame.display.flip()

            prev = current
            name = shape_names[current]
            corners = shapes[name]
            warped = warp_forward(src, corners, W, H)
            warped_surf = numpy_to_surface(warped)

        screen.fill((30, 30, 30))
        if warped_surf:
            screen.blit(warped_surf, (0, 0))
            pygame.draw.polygon(screen, (0, 255, 0), shapes[shape_names[current]], 2)


        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()