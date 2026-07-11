import pygame
import numpy as np

W, H = 500, 500
FRAMES = 60


def draw_circle_img(size):
    surf = pygame.Surface((size, size))
    surf.fill((30, 30, 30))
    pygame.draw.circle(surf, (80, 160, 255), (size // 2, size // 2), size // 2 - 10)
    return pygame.surfarray.array3d(surf).swapaxes(0, 1).astype(np.float32)


def draw_square_img(size):
    surf = pygame.Surface((size, size))
    surf.fill((30, 30, 30))
    m = 10
    pygame.draw.rect(surf, (255, 120, 60), (m, m, size - 2*m, size - 2*m))
    return pygame.surfarray.array3d(surf).swapaxes(0, 1).astype(np.float32)


def warp_triangle(out, src_img, dst_tri, src_tri):
    ax, ay = dst_tri[0]; bx, by = dst_tri[1]; cx, cy = dst_tri[2]
    sa = np.array(src_tri[0], float)
    sb = np.array(src_tri[1], float)
    sc = np.array(src_tri[2], float)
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

    src_u = np.clip(U*sa[0] + V*sb[0] + Ww*sc[0], 0, 1)
    src_v = np.clip(U*sa[1] + V*sb[1] + Ww*sc[1], 0, 1)

    ih, iw = src_img.shape[:2]
    x = src_u * (iw - 1)
    y = src_v * (ih - 1)
    x0 = np.floor(x).astype(int)
    y0 = np.floor(y).astype(int)
    x1 = np.clip(x0+1, 0, iw-1)
    y1 = np.clip(y0+1, 0, ih-1)
    dx = (x - x0)[..., np.newaxis]
    dy = (y - y0)[..., np.newaxis]
    colors = (src_img[y0, x0]*(1-dx)*(1-dy) +
              src_img[y0, x1]*dx*(1-dy) +
              src_img[y1, x0]*(1-dx)*dy +
              src_img[y1, x1]*dx*dy).astype(np.uint8)
    out[ymin:ymax+1, xmin:xmax+1][mask] = colors[mask]


def render_frame(src_img, dst_img, pts_src, pts_dst, t):
    pts_mid = [(1-t)*np.array(s) + t*np.array(d) for s, d in zip(pts_src, pts_dst)]

    tri_indices = [(0, 1, 2), (1, 3, 2)]

    norm_src = [[0.0,0.0],[1.0,0.0],[0.0,1.0],[1.0,1.0]]
    norm_dst = [[0.0,0.0],[1.0,0.0],[0.0,1.0],[1.0,1.0]]

    # варпинг src -> mid
    out_src = np.zeros((H, W, 3), np.uint8)
    # варпинг dst -> mid
    out_dst = np.zeros((H, W, 3), np.uint8)

    for ti in tri_indices:
        mid_tri = [pts_mid[i].tolist() for i in ti]
        s_tri = [norm_src[i] for i in ti]
        d_tri = [norm_dst[i] for i in ti]
        warp_triangle(out_src, src_img, mid_tri, s_tri)
        warp_triangle(out_dst, dst_img, mid_tri, d_tri)

    # cross-dissolve
    frame = ((1-t)*out_src.astype(float) + t*out_dst.astype(float)).astype(np.uint8)
    return frame


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("10-А: Морфинг круг -> квадрат")
    font = pygame.font.SysFont(None, 24)

    SIZE = 480
    src_img = draw_circle_img(SIZE)
    dst_img = draw_square_img(SIZE)

    margin = 10
    # 4 угла на экране
    pts_src = [[margin, margin], [W-margin, margin], [margin, H-margin], [W-margin, H-margin]]
    pts_dst = [[margin, margin], [W-margin, margin], [margin, H-margin], [W-margin, H-margin]]

    frames = []
    animating = False
    anim_idx = 0
    current_surf = None

    # рендер начального кадра
    f = render_frame(src_img, dst_img, pts_src, pts_dst, 0.0)
    current_surf = pygame.surfarray.make_surface(f.swapaxes(0,1))

    clock = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and not animating:
                # рендерим все кадры
                frames = []
                screen.fill((30,30,30))
                pygame.display.flip()
                for i in range(FRAMES+1):
                    t = i / FRAMES
                    frames.append(render_frame(src_img, dst_img, pts_src, pts_dst, t))
                animating = True
                anim_idx = 0

        if animating:
            f = frames[anim_idx]
            current_surf = pygame.surfarray.make_surface(f.swapaxes(0,1))
            anim_idx += 1
            if anim_idx > FRAMES:
                animating = False

        screen.fill((30,30,30))
        if current_surf:
            screen.blit(current_surf, (0,0))
        pygame.display.flip()
        clock.tick(30)

    pygame.quit()


if __name__ == "__main__":
    main()