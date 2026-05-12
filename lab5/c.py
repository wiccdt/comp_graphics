import pygame
import random

pygame.init()
screen = pygame.display.set_mode((800, 600))

mode = 'outer'
outer = []
holes = []
current_hole = []
triangles = []
done = False


def draw_pixel(x, y, color):
    rect = pygame.Rect(x, y, 3, 3)
    pygame.draw.rect(screen, color, rect)


def area_sign(verts):
    s = 0
    n = len(verts)
    for i in range(n):
        x1, y1 = verts[i]
        x2, y2 = verts[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return s


def ensure_ccw(verts):
    if area_sign(verts) < 0:
        return list(reversed(verts))
    return list(verts)


def ensure_cw(verts):
    if area_sign(verts) > 0:
        return list(reversed(verts))
    return list(verts)


def is_point_in_triangle(p, a, b, c):
    def sign(ax, ay, bx, by, cx, cy):
        return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    px, py = p
    s1 = sign(a[0], a[1], b[0], b[1], px, py)
    s2 = sign(b[0], b[1], c[0], c[1], px, py)
    s3 = sign(c[0], c[1], a[0], a[1], px, py)
    if s1 == 0 or s2 == 0 or s3 == 0:
        return False
    return (s1 > 0 and s2 > 0 and s3 > 0) or (s1 < 0 and s2 < 0 and s3 < 0)


def is_convex(prev, curr, nxt, ccw):
    cross = (prev[0] - curr[0]) * (nxt[1] - curr[1]) - (prev[1] - curr[1]) * (nxt[0] - curr[0])
    return cross < 0 if ccw else cross > 0


def is_ear(verts, i, ccw):
    n = len(verts)
    prev = verts[(i - 1) % n]
    curr = verts[i]
    nxt = verts[(i + 1) % n]
    if not is_convex(prev, curr, nxt, ccw):
        return False
    for j in range(n):
        if j in (i, (i - 1) % n, (i + 1) % n):
            continue
        if is_point_in_triangle(verts[j], prev, curr, nxt):
            return False
    return True


def ear_clipping(verts):
    if len(verts) < 3:
        return []
    v = list(verts)
    tris = []
    ccw = area_sign(v) > 0
    while len(v) > 3:
        found = False
        for i in range(len(v)):
            if is_ear(v, i, ccw):
                prev = v[(i - 1) % len(v)]
                curr = v[i]
                nxt = v[(i + 1) % len(v)]
                tris.append((prev, curr, nxt))
                v.pop(i)
                found = True
                break
        if not found:
            break
    if len(v) == 3:
        tris.append((v[0], v[1], v[2]))
    return tris


def find_rightmost(verts):
    idx = 0
    for i in range(1, len(verts)):
        if verts[i][0] > verts[idx][0]:
            idx = i
    return idx


def ray_intersects_segment(p, a, b):
    px, py = p
    ax, ay = a
    bx, by = b
    if ay == by:
        return False
    if py < min(ay, by) or py >= max(ay, by):
        return False
    t = (py - ay) / (by - ay)
    ix = ax + t * (bx - ax)
    return ix >= px


def find_visible_vertex(hole_verts, outer_verts):
    hi = find_rightmost(hole_verts)
    M = hole_verts[hi]

    best_ix = float('inf')
    best_edge = None

    n = len(outer_verts)
    for i in range(n):
        a = outer_verts[i]
        b = outer_verts[(i + 1) % n]
        if ray_intersects_segment(M, a, b):
            ax, ay = a
            bx, by = b
            py = M[1]
            t = (py - ay) / (by - ay) if by != ay else 0
            ix = ax + t * (bx - ax)
            if ix < best_ix:
                best_ix = ix
                best_edge = i

    if best_edge is None:
        best_vi = 0
        best_dist = float('inf')
        for i, v in enumerate(outer_verts):
            d = (v[0] - M[0]) ** 2 + (v[1] - M[1]) ** 2
            if d < best_dist:
                best_dist = d
                best_vi = i
        return hi, best_vi

    a = outer_verts[best_edge]
    b = outer_verts[(best_edge + 1) % n]
    candidate_vi = best_edge if a[0] > b[0] else (best_edge + 1) % n
    P = outer_verts[candidate_vi]

    for i, v in enumerate(outer_verts):
        if i == candidate_vi:
            continue
        if is_point_in_triangle(v, M, (best_ix, M[1]), P):
            angle_v = (v[0] - M[0]) / ((v[0] - M[0]) ** 2 + (v[1] - M[1]) ** 2 + 1e-9)
            angle_p = (P[0] - M[0]) / ((P[0] - M[0]) ** 2 + (P[1] - M[1]) ** 2 + 1e-9)
            if angle_v > angle_p:
                candidate_vi = i
                P = v

    return hi, candidate_vi


def merge_hole_into_polygon(outer_verts, hole_verts):
    hi, oi = find_visible_vertex(hole_verts, outer_verts)
    rotated_hole = hole_verts[hi:] + hole_verts[:hi]
    new_poly = (
        outer_verts[:oi + 1] +
        rotated_hole +
        [rotated_hole[0]] +
        [outer_verts[oi]] +
        outer_verts[oi + 1:]
    )
    return new_poly


def triangulate_with_holes(outer, holes):
    poly = ensure_ccw(outer)
    for hole in holes:
        if len(hole) < 3:
            continue
        h_cw = ensure_cw(hole)
        poly = merge_hole_into_polygon(poly, h_cw)
    return ear_clipping(poly)


def redraw():
    screen.fill((0, 0, 0))

    if done:
        for tri, color in triangles:
            pygame.draw.polygon(screen, color, tri)

    # Внешний контур
    if len(outer) >= 2:
        closed = done or mode == 'hole'
        pygame.draw.lines(screen, (255, 255, 255), closed, outer, 1)
    for p in outer:
        draw_pixel(p[0], p[1], (255, 0, 0))

    # Готовые дыры
    for hole in holes:
        if len(hole) >= 2:
            pygame.draw.lines(screen, (255, 255, 255), True, hole, 1)
        for p in hole:
            draw_pixel(p[0], p[1], (255, 0, 0))

    # Текущая дыра
    if len(current_hole) >= 2:
        pygame.draw.lines(screen, (255, 255, 255), False, current_hole, 1)
    for p in current_hole:
        draw_pixel(p[0], p[1], (255, 0, 0))

    pygame.display.flip()


running = True
redraw()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not done and mode == 'hole':
                if len(current_hole) >= 3:
                    holes.append(current_hole[:])
                if len(outer) >= 3:
                    tris = triangulate_with_holes(outer, holes)
                    triangles = [(tri, (random.randint(100, 255), random.randint(100, 255), random.randint(100, 255))) for tri in tris]
                    done = True
                redraw()

            elif event.key == pygame.K_RETURN and done:
                outer = []
                holes = []
                current_hole = []
                triangles = []
                done = False
                mode = 'outer'
                redraw()

        elif event.type == pygame.MOUSEBUTTONDOWN and not done:
            mx, my = pygame.mouse.get_pos()

            if mode == 'outer':
                if len(outer) >= 3 and abs(outer[0][0] - mx) < 5 and abs(outer[0][1] - my) < 5:
                    mode = 'hole'
                    current_hole = []
                else:
                    outer.append((mx, my))
                redraw()

            elif mode == 'hole':
                if len(current_hole) >= 3 and abs(current_hole[0][0] - mx) < 5 and abs(current_hole[0][1] - my) < 5:
                    holes.append(current_hole[:])
                    current_hole = []
                else:
                    current_hole.append((mx, my))
                redraw()

pygame.quit()