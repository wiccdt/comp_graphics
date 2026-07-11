import pygame
import numpy as np
import os

W, H = 600, 600


def load_image(size):
    folder = os.path.dirname(os.path.abspath(__file__))
    surf = pygame.image.load(os.path.join(folder, "lenin.png"))
    surf = pygame.transform.scale(surf, (size, size))
    return pygame.surfarray.array3d(surf).swapaxes(0, 1)


def warp(src_img, corners, out_w, out_h):
    p0, p1, p2, p3 = [np.array(c, float) for c in corners]
    xs = [c[0] for c in corners]
    ys = [c[1] for c in corners]
    xmin = max(0, int(min(xs)))
    xmax = min(out_w - 1, int(max(xs)))
    ymin = max(0, int(min(ys)))
    ymax = min(out_h - 1, int(max(ys)))

    # Сетка всех пикселей сразу
    gx, gy = np.meshgrid(
        np.arange(xmin, xmax + 1),
        np.arange(ymin, ymax + 1)
    )
    px_all = gx.ravel().astype(float)
    py_all = gy.ravel().astype(float)

    # Векторизованный метод Ньютона
    u = np.full(len(px_all), 0.5)
    v = np.full(len(px_all), 0.5)

    for _ in range(30):
        pt_x = (1-u)*(1-v)*p0[0] + u*(1-v)*p1[0] + u*v*p2[0] + (1-u)*v*p3[0]
        pt_y = (1-u)*(1-v)*p0[1] + u*(1-v)*p1[1] + u*v*p2[1] + (1-u)*v*p3[1]

        dpdu_x = -(1-v)*p0[0] + (1-v)*p1[0] + v*p2[0] - v*p3[0]
        dpdu_y = -(1-v)*p0[1] + (1-v)*p1[1] + v*p2[1] - v*p3[1]
        dpdv_x = -(1-u)*p0[0] - u*p1[0] + u*p2[0] + (1-u)*p3[0]
        dpdv_y = -(1-u)*p0[1] - u*p1[1] + u*p2[1] + (1-u)*p3[1]

        res_x = pt_x - px_all
        res_y = pt_y - py_all

        det = dpdu_x * dpdv_y - dpdu_y * dpdv_x
        safe = np.abs(det) > 1e-10

        # система J * delta = -res
        du = np.where(safe, ( dpdv_y * res_x - dpdv_x * res_y) / np.where(safe, det, 1), 0)
        dv = np.where(safe, (-dpdu_y * res_x + dpdu_x * res_y) / np.where(safe, det, 1), 0)

        u -= du
        v -= dv

        if np.max(np.abs(du) + np.abs(dv)) < 1e-7:
            break

    # Отбираем только попавшие пиксели
    mask = (u >= 0) & (u <= 1) & (v >= 0) & (v <= 1)
    u_valid = np.clip(u[mask], 0, 1)
    v_valid = np.clip(v[mask], 0, 1)
    px_valid = px_all[mask].astype(int)
    py_valid = py_all[mask].astype(int)

    # билинейная интерполяция
    h, w = src_img.shape[:2]
    x = u_valid * (w - 1)
    y = v_valid * (h - 1)
    x0 = np.floor(x).astype(int)
    y0 = np.floor(y).astype(int)
    x1 = np.clip(x0 + 1, 0, w - 1)
    y1 = np.clip(y0 + 1, 0, h - 1)
    x0 = np.clip(x0, 0, w - 1)
    y0 = np.clip(y0, 0, h - 1)
    dx = (x - x0)[:, None]
    dy = (y - y0)[:, None]

    colors = (src_img[y0, x0] * (1 - dx) * (1 - dy) +
              src_img[y0, x1] * dx * (1 - dy) +
              src_img[y1, x0] * (1 - dx) * dy +
              src_img[y1, x1] * dx * dy).astype(np.uint8)

    out = np.zeros((out_h, out_w, 3), dtype=np.uint8)
    out[py_valid, px_valid] = colors
    return out


def numpy_to_surface(arr):
    return pygame.surfarray.make_surface(arr.swapaxes(0, 1))


def nearest_corner(corners, pos, radius=20):
    for i, c in enumerate(corners):
        if abs(c[0] - pos[0]) < radius and abs(c[1] - pos[1]) < radius:
            return i
    return None


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    font = pygame.font.SysFont(None, 26)

    src = load_image(256)

    corners = [
        [150, 80],  [450, 80],
        [500, 520], [100, 520],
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
            warped = warp(src, corners, W, H)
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