import pygame
import numpy as np
import os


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


def nearest_corner(corners, pos, radius=20):
    for i, c in enumerate(corners):
        if abs(c[0] - pos[0]) < radius and abs(c[1] - pos[1]) < radius:
            return i
    return None


W, H = 600, 600


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    font = pygame.font.SysFont(None, 24)

    src = load_image(256)

    corners = [
        [100, 100], [500, 100],
        [500, 450], [100, 450],
    ]

    drag_idx = None
    warped_surf = None
    need_warp = True

    loading_surf = font.render("Считаю варпинг...", True, (255, 200, 0))

    clock = pygame.time.Clock()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                drag_idx = nearest_corner(corners, event.pos)
            elif event.type == pygame.MOUSEMOTION and drag_idx is not None:
                corners[drag_idx] = list(event.pos)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if drag_idx is not None:
                    drag_idx = None
                    need_warp = True

        if need_warp:
            need_warp = False
            screen.fill((30, 30, 30))
            screen.blit(loading_surf, (W // 2 - 100, H // 2))
            pygame.display.flip()
            warped = warp_forward(src, corners, W, H)
            warped_surf = numpy_to_surface(warped)

        screen.fill((30, 30, 30))
        if warped_surf:
            screen.blit(warped_surf, (0, 0))

        pygame.draw.polygon(screen, (0, 255, 0), corners, 2)
        for i, c in enumerate(corners):
            col = (255, 255, 0) if i == drag_idx else (255, 80, 80)
            pygame.draw.circle(screen, col, (int(c[0]), int(c[1])), 8)


        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()