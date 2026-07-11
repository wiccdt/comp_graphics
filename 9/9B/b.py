import pygame
import numpy as np
import os

W, H = 600, 600
GRID = 4  # 4x4 точки


def load_image(size):
    folder = os.path.dirname(os.path.abspath(__file__))
    surf = pygame.image.load(os.path.join(folder, "lenin.png"))
    surf = pygame.transform.scale(surf, (size, size))
    return pygame.surfarray.array3d(surf).swapaxes(0, 1)


def bilinear_sample(img, u, v):
    h, w = img.shape[:2]
    x = np.clip(u * (w - 1), 0, w - 1)
    y = np.clip(v * (h - 1), 0, h - 1)
    x0, y0 = int(x), int(y)
    x1, y1 = min(x0 + 1, w - 1), min(y0 + 1, h - 1)
    dx, dy = x - x0, y - y0
    c = (img[y0, x0] * (1-dx) * (1-dy) +
         img[y0, x1] * dx * (1-dy) +
         img[y1, x0] * (1-dx) * dy +
         img[y1, x1] * dx * dy)
    return c.astype(np.uint8)


def barycentric(px, py, ax, ay, bx, by, cx, cy):
    denom = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(denom) < 1e-10:
        return -1, -1, -1
    u = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / denom
    v = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / denom
    w = 1 - u - v
    return u, v, w


def warp_triangle(out, src_img, dst_tri, src_tri):
    xs = [p[0] for p in dst_tri]
    ys = [p[1] for p in dst_tri]
    xmin, xmax = max(0, int(min(xs))), min(out.shape[1]-1, int(max(xs)))
    ymin, ymax = max(0, int(min(ys))), min(out.shape[0]-1, int(max(ys)))
    ax, ay = dst_tri[0]; bx, by = dst_tri[1]; cx, cy = dst_tri[2]
    sa, sb, sc = np.array(src_tri[0], float), np.array(src_tri[1], float), np.array(src_tri[2], float)
    for py in range(ymin, ymax + 1):
        for px in range(xmin, xmax + 1):
            u, v, w = barycentric(px, py, ax, ay, bx, by, cx, cy)
            if u >= 0 and v >= 0 and w >= 0:
                src_pt = u * sa + v * sb + w * sc
                out[py, px] = bilinear_sample(src_img, src_pt[0], src_pt[1])


def make_grid(grid_n, w, h):
    margin = 60
    pts_dst, pts_src = [], []
    for r in range(grid_n):
        for c in range(grid_n):
            x = margin + (w - 2*margin) * c / (grid_n - 1)
            y = margin + (h - 2*margin) * r / (grid_n - 1)
            pts_dst.append([x, y])
            pts_src.append([c / (grid_n - 1), r / (grid_n - 1)])
    return pts_dst, pts_src


def make_triangles(grid_n):
    tris = []
    for r in range(grid_n - 1):
        for c in range(grid_n - 1):
            i0 = r * grid_n + c  # Левый верхний угол ячейки
            i1 = i0 + 1  # Правый верхний угол (сосед справа)
            i2 = i0 + grid_n  # Левый нижний угол (сосед снизу)
            i3 = i2 + 1  # Правый нижний угол (диагональный сосед)
            tris.append((i0, i1, i2))
            tris.append((i1, i3, i2))
    return tris


def nearest_point(pts, pos, radius=15):
    for i, p in enumerate(pts):
        if abs(p[0] - pos[0]) < radius and abs(p[1] - pos[1]) < radius:
            return i
    return None


def numpy_to_surface(arr):
    return pygame.surfarray.make_surface(arr.swapaxes(0, 1))


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    font = pygame.font.SysFont(None, 24)

    src = load_image(512)
    pts_dst, pts_src = make_grid(GRID, W, H)
    tri_indices = make_triangles(GRID)

    drag_idx = None
    need_warp = True
    warped_surf = None
    loading_surf = font.render("Считаю варпинг...", True, (255, 200, 0))

    clock = pygame.time.Clock()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                drag_idx = nearest_point(pts_dst, event.pos)
            elif event.type == pygame.MOUSEMOTION and drag_idx is not None:
                pts_dst[drag_idx] = list(event.pos)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if drag_idx is not None:
                    drag_idx = None
                    need_warp = True

        if need_warp:
            need_warp = False
            screen.fill((30, 30, 30))
            screen.blit(loading_surf, (W//2 - 100, H//2))
            pygame.display.flip()

            out = np.zeros((H, W, 3), dtype=np.uint8)
            for ti in tri_indices:
                dst_tri = [pts_dst[i] for i in ti]
                src_tri = [pts_src[i] for i in ti]
                warp_triangle(out, src, dst_tri, src_tri)
            warped_surf = numpy_to_surface(out)

        screen.fill((30, 30, 30))
        if warped_surf:
            screen.blit(warped_surf, (0, 0))

        for ti in tri_indices:
            tri = [pts_dst[i] for i in ti]
            pygame.draw.polygon(screen, (0, 200, 0), tri, 1)

        for i, p in enumerate(pts_dst):
            col = (255, 255, 0) if i == drag_idx else (255, 80, 80)
            pygame.draw.circle(screen, col, (int(p[0]), int(p[1])), 6)


        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()