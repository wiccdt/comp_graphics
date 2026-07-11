import pygame
import numpy as np
import os
W, H = 600, 600

def load_image(size):
    folder = os.path.dirname(os.path.abspath(__file__))
    surf = pygame.image.load(os.path.join(folder, "lenin.png"))
    surf = pygame.transform.scale(surf, (size, size))
    return pygame.surfarray.array3d(surf).swapaxes(0, 1).astype(np.float32)


def bilinear_sample_grid(img, u, v):
    h, w = img.shape[:2]
    x = np.clip(u * (w - 1), 0, w - 1)
    y = np.clip(v * (h - 1), 0, h - 1)
    x0 = np.floor(x).astype(int)
    y0 = np.floor(y).astype(int)
    x1 = np.clip(x0 + 1, 0, w - 1)
    y1 = np.clip(y0 + 1, 0, h - 1)
    dx = (x - x0)[..., np.newaxis]
    dy = (y - y0)[..., np.newaxis]
    c = (img[y0, x0] * (1-dx) * (1-dy) +
         img[y0, x1] * dx * (1-dy) +
         img[y1, x0] * (1-dx) * dy +
         img[y1, x1] * dx * dy)
    return c.astype(np.uint8)


def numpy_to_surface(arr):
    return pygame.surfarray.make_surface(arr.swapaxes(0, 1))


def circumcircle(ax, ay, bx, by, cx, cy):
    d = 2 * (ax*(by-cy) + bx*(cy-ay) + cx*(ay-by)) # d = 2 * определитель матрицы координат
    if abs(d) < 1e-10:
        return 0, 0, float('inf')
    ux = ((ax*ax+ay*ay)*(by-cy) + (bx*bx+by*by)*(cy-ay) + (cx*cx+cy*cy)*(ay-by)) / d
    uy = ((ax*ax+ay*ay)*(cx-bx) + (bx*bx+by*by)*(ax-cx) + (cx*cx+cy*cy)*(bx-ax)) / d
    r2 = (ax-ux)**2 + (ay-uy)**2
    return ux, uy, r2


def bowyer_watson(points):
    pts = [list(p) for p in points]
    n = len(pts)

    big = 1e5
    pts.append([-big, -big])
    pts.append([ big*3, -big])
    pts.append([-big, big*3])
    si, sj, sk = n, n+1, n+2

    triangles = [(si, sj, sk)]

    for p_idx in range(n):
        px, py = pts[p_idx]

        bad = []
        for tri in triangles:
            ax, ay = pts[tri[0]]
            bx, by = pts[tri[1]]
            cx, cy = pts[tri[2]]
            ux, uy, r2 = circumcircle(ax, ay, bx, by, cx, cy)
            if (px-ux)**2 + (py-uy)**2 < r2:
                bad.append(tri)

        edges = []
        for tri in bad:
            for edge in [(tri[0],tri[1]), (tri[1],tri[2]), (tri[2],tri[0])]:
                edges.append(edge)

        boundary = []
        for edge in edges:
            rev = (edge[1], edge[0])
            if rev not in edges:
                boundary.append(edge)

        for tri in bad:
            triangles.remove(tri)

        for edge in boundary:
            triangles.append((edge[0], edge[1], p_idx))

    result = [t for t in triangles if si not in t and sj not in t and sk not in t]
    return result


def warp_triangle(out, src_img, dst_tri, src_tri):
    ax, ay = dst_tri[0]; bx, by = dst_tri[1]; cx, cy = dst_tri[2]
    sa, sb, sc = np.array(src_tri[0], float), np.array(src_tri[1], float), np.array(src_tri[2], float)
    xmin = max(0, int(min(ax, bx, cx)))
    xmax = min(out.shape[1]-1, int(max(ax, bx, cx)))
    ymin = max(0, int(min(ay, by, cy)))
    ymax = min(out.shape[0]-1, int(max(ay, by, cy)))
    if xmin > xmax or ymin > ymax:
        return
    PX, PY = np.meshgrid(np.arange(xmin, xmax+1, dtype=float),
                         np.arange(ymin, ymax+1, dtype=float))
    denom = (by-cy)*(ax-cx) + (cx-bx)*(ay-cy)
    if abs(denom) < 1e-10:
        return
    U  = ((by-cy)*(PX-cx) + (cx-bx)*(PY-cy)) / denom
    V  = ((cy-ay)*(PX-cx) + (ax-cx)*(PY-cy)) / denom
    Ww = 1 - U - V
    mask = (U >= 0) & (V >= 0) & (Ww >= 0)
    src_u = U*sa[0] + V*sb[0] + Ww*sc[0]
    src_v = U*sa[1] + V*sb[1] + Ww*sc[1]
    colors = bilinear_sample_grid(src_img, src_u, src_v)
    out[ymin:ymax+1, xmin:xmax+1][mask] = colors[mask]


def screen_to_uv(px, py, margin=60):
    u = float(np.clip((px - margin) / (W - 2*margin), 0, 1))
    v = float(np.clip((py - margin) / (H - 2*margin), 0, 1))
    return u, v


def nearest_point(pts, pos, radius=12):
    for i, p in enumerate(pts):
        if abs(p[0]-pos[0]) < radius and abs(p[1]-pos[1]) < radius:
            return i
    return None


def do_warp(src, pts_dst, pts_src):
    if len(pts_dst) < 3:
        return np.zeros((H, W, 3), dtype=np.uint8)
    triangles = bowyer_watson(pts_dst)
    out = np.zeros((H, W, 3), dtype=np.uint8)
    for t in triangles:
        warp_triangle(out, src, [pts_dst[i] for i in t], [pts_src[i] for i in t])
    return out


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    font = pygame.font.SysFont(None, 24)
    src = load_image(512)

    margin = 60
    pts_dst = [[margin,margin],[W-margin,margin],[W-margin,H-margin],[margin,H-margin]]
    pts_src = [list(screen_to_uv(p[0],p[1])) for p in pts_dst]

    drag_idx = None
    need_warp = True
    warped_surf = None
    tri_cache = []
    loading_surf = font.render("Считаю варпинг...", True, (255,200,0))

    clock = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    idx = nearest_point(pts_dst, event.pos)
                    if idx is not None:
                        drag_idx = idx
                    else:
                        pts_dst.append(list(event.pos))
                        pts_src.append(list(screen_to_uv(*event.pos)))
                        need_warp = True
                elif event.button == 3:
                    idx = nearest_point(pts_dst, event.pos)
                    if idx is not None and len(pts_dst) > 3:
                        pts_dst.pop(idx)
                        pts_src.pop(idx)
                        need_warp = True
            elif event.type == pygame.MOUSEMOTION and drag_idx is not None:
                pts_dst[drag_idx] = list(event.pos)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if drag_idx is not None:
                    drag_idx = None
                    need_warp = True

        if need_warp:
            need_warp = False
            screen.fill((30,30,30))
            screen.blit(loading_surf, (W//2-100, H//2))
            pygame.display.flip()
            tri_cache = bowyer_watson(pts_dst)
            warped_surf = numpy_to_surface(do_warp(src, pts_dst, pts_src))

        screen.fill((30,30,30))
        if warped_surf:
            screen.blit(warped_surf, (0,0))
        for t in tri_cache:
            pygame.draw.polygon(screen, (0,200,0), [pts_dst[i] for i in t], 1)
        for i, p in enumerate(pts_dst):
            col = (255,255,0) if i == drag_idx else (255,80,80)
            pygame.draw.circle(screen, col, (int(p[0]),int(p[1])), 6)
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()

if __name__ == "__main__":
    main()