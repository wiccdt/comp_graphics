import pygame
import numpy as np
import os

W, H = 800, 400
IMG_W, IMG_H = 400, 400
FRAMES = 30
FOLDER = os.path.dirname(os.path.abspath(__file__))


def load(name):
    path = os.path.join(FOLDER, name)
    surf = pygame.image.load(path)
    surf = pygame.transform.scale(surf, (IMG_W, IMG_H))
    return pygame.surfarray.array3d(surf).swapaxes(0,1).astype(np.float32)


def warp_triangle(out, src_img, dst_tri, src_norm):
    ax,ay=dst_tri[0]
    bx,by=dst_tri[1]
    cx,cy=dst_tri[2]
    sa=np.array(src_norm[0],float)
    sb=np.array(src_norm[1],float)
    sc=np.array(src_norm[2],float)
    xmin=max(0,int(min(ax,bx,cx)))
    xmax=min(out.shape[1]-1,int(max(ax,bx,cx)))
    ymin=max(0,int(min(ay,by,cy)))
    ymax=min(out.shape[0]-1,int(max(ay,by,cy)))
    if xmin>xmax or ymin>ymax: return
    PX,PY=np.meshgrid(np.arange(xmin,xmax+1,dtype=float),np.arange(ymin,ymax+1,dtype=float))
    denom=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
    if abs(denom)<1e-10: return
    U=((by-cy)*(PX-cx)+(cx-bx)*(PY-cy))/denom
    V=((cy-ay)*(PX-cx)+(ax-cx)*(PY-cy))/denom
    Ww=1-U-V
    mask=(U>=0)&(V>=0)&(Ww>=0)
    su=np.clip(U*sa[0]+V*sb[0]+Ww*sc[0],0,1)
    sv=np.clip(U*sa[1]+V*sb[1]+Ww*sc[1],0,1)
    ih,iw=src_img.shape[:2]
    x=su*(iw-1); y=sv*(ih-1)
    x0=np.floor(x).astype(int); y0=np.floor(y).astype(int)
    x1=np.clip(x0+1,0,iw-1); y1=np.clip(y0+1,0,ih-1)
    dx=(x-x0)[...,np.newaxis]; dy=(y-y0)[...,np.newaxis]
    colors=(src_img[y0,x0]*(1-dx)*(1-dy)+src_img[y0,x1]*dx*(1-dy)+
            src_img[y1,x0]*(1-dx)*dy+src_img[y1,x1]*dx*dy).astype(np.uint8)
    out[ymin:ymax+1,xmin:xmax+1][mask]=colors[mask]


def bowyer_watson(points):
    pts=[list(p) for p in points]; n=len(pts)
    big=1e5
    pts+=[[-big,-big],[big*3,-big],[-big,big*3]]
    si,sj,sk=n,n+1,n+2
    triangles=[(si,sj,sk)]
    for p_idx in range(n):
        px,py=pts[p_idx]; bad=[]
        for tri in triangles:
            ax,ay=pts[tri[0]]; bx,by=pts[tri[1]]; cx,cy=pts[tri[2]]
            d=2*(ax*(by-cy)+bx*(cy-ay)+cx*(ay-by))
            if abs(d)<1e-10: continue
            ux=((ax*ax+ay*ay)*(by-cy)+(bx*bx+by*by)*(cy-ay)+(cx*cx+cy*cy)*(ay-by))/d
            uy=((ax*ax+ay*ay)*(cx-bx)+(bx*bx+by*by)*(ax-cx)+(cx*cx+cy*cy)*(bx-ax))/d
            r2=(ax-ux)**2+(ay-uy)**2
            if (px-ux)**2+(py-uy)**2<r2: bad.append(tri)
        edges=[]
        for tri in bad:
            for e in [(tri[0],tri[1]),(tri[1],tri[2]),(tri[2],tri[0])]: edges.append(e)
        boundary=[e for e in edges if (e[1],e[0]) not in edges]
        for tri in bad: triangles.remove(tri)
        for e in boundary: triangles.append((e[0],e[1],p_idx))
    return [t for t in triangles if si not in t and sj not in t and sk not in t]


def resample_contour(pts, n):
    pts = np.array(pts, float)
    diffs = np.diff(pts, axis=0)
    # евклид
    dists = np.sqrt((diffs**2).sum(axis=1))
    # [0, длина1, длина1+длина2, ...]
    cumlen = np.concatenate([[0], np.cumsum(dists)])
    total = cumlen[-1]
    target = np.linspace(0, total, n, endpoint=False)
    result = []

    for t in target:

        idx = np.searchsorted(cumlen, t, side='right') - 1
        idx = np.clip(idx, 0, len(pts) - 2)

        # насколько продвинулись вдоль отрезка (0..1)
        frac = (t - cumlen[idx]) / max(dists[idx], 1e-10)
        # Линейная интерполяция между двумя соседними точками
        p = pts[idx] + frac * (pts[idx + 1] - pts[idx])
        result.append(p.tolist())

    return result


def render_frame(img1, img2, pts1_norm, pts2_norm, t):
    corners = [[0.,0.],[1.,0.],[0.,1.],[1.,1.]]
    all1 = corners + pts1_norm
    all2 = corners + pts2_norm
    pts_mid = [(1-t)*np.array(p1)+t*np.array(p2) for p1,p2 in zip(all1,all2)]
    pts_mid_px = [[p[0]*IMG_W, p[1]*IMG_H] for p in pts_mid]
    tris = bowyer_watson(pts_mid_px)
    out1 = np.zeros((IMG_H,IMG_W,3),np.uint8)
    out2 = np.zeros((IMG_H,IMG_W,3),np.uint8)
    for tri in tris:
        dst=[pts_mid_px[i] for i in tri]
        warp_triangle(out1,img1,dst,[all1[i] for i in tri])
        warp_triangle(out2,img2,dst,[all2[i] for i in tri])
    return ((1-t)*out1.astype(float)+t*out2.astype(float)).astype(np.uint8)


N_CONTOUR = 12

STATE_DRAW1 = 0
STATE_DRAW2 = 1
STATE_ANIM  = 2


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    font = pygame.font.SysFont(None, 22)

    img1 = load("lenin.png")
    img2 = load("sergey.jpeg")
    surf1 = pygame.surfarray.make_surface(img1.astype(np.uint8).swapaxes(0,1))
    surf2 = pygame.surfarray.make_surface(img2.astype(np.uint8).swapaxes(0,1))

    contour1_px = []
    contour2_px = []
    state = STATE_DRAW1

    anim_frames = []
    anim_idx = 0
    current_surf = None

    pts1_norm = []
    pts2_norm = []

    clock = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                if state == STATE_DRAW1 and mx < IMG_W:
                    contour1_px.append([mx, my])
                elif state == STATE_DRAW2 and mx >= IMG_W:
                    contour2_px.append([mx - IMG_W, my])

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    # сброс
                    state = STATE_DRAW1
                    contour1_px = []; contour2_px = []
                    anim_frames = []; pts1_norm = []; pts2_norm = []

                elif event.key == pygame.K_RETURN:
                    if state == STATE_DRAW1 and len(contour1_px) >= 3:
                        state = STATE_DRAW2
                    elif state == STATE_DRAW2 and len(contour2_px) >= 3:
                        state = STATE_ANIM

                elif event.key == pygame.K_SPACE and state == STATE_ANIM and not anim_frames:
                    # ресэмплируем контуры до N_CONTOUR точек
                    c1 = resample_contour(contour1_px + [contour1_px[0]], N_CONTOUR)
                    c2 = resample_contour(contour2_px + [contour2_px[0]], N_CONTOUR)
                    pts1_norm = [[p[0]/IMG_W, p[1]/IMG_H] for p in c1]
                    pts2_norm = [[p[0]/IMG_W, p[1]/IMG_H] for p in c2]

                    screen.fill((30,30,30))
                    msg = font.render("Рендеринг...", True, (255,200,0))
                    screen.blit(msg,(W//2-60,H//2)); pygame.display.flip()

                    anim_frames = []
                    for i in range(FRAMES+1):
                        anim_frames.append(render_frame(img1,img2,pts1_norm,pts2_norm,i/FRAMES))
                    anim_idx = 0

        # обновляем анимацию
        if anim_frames:
            f = anim_frames[anim_idx % len(anim_frames)]
            current_surf = pygame.surfarray.make_surface(f.swapaxes(0,1))
            anim_idx += 1

        screen.fill((30,30,30))

        if anim_frames and current_surf:
            screen.blit(current_surf,(W//2-IMG_W//2,0))
        else:
            screen.blit(surf1,(0,0))
            screen.blit(surf2,(IMG_W,0))
            pygame.draw.line(screen,(100,100,100),(IMG_W,0),(IMG_W,H),2)

            # рисуем контур 1
            if len(contour1_px) > 1:
                pygame.draw.lines(screen,(255,100,100),False,[(int(p[0]),int(p[1])) for p in contour1_px],2)
            for p in contour1_px:
                pygame.draw.circle(screen,(255,80,80),(int(p[0]),int(p[1])),4)

            # рисуем контур 2
            if len(contour2_px) > 1:
                pts2_scr = [(int(p[0]+IMG_W),int(p[1])) for p in contour2_px]
                pygame.draw.lines(screen,(80,180,255),False,pts2_scr,2)
            for p in contour2_px:
                pygame.draw.circle(screen,(80,180,255),(int(p[0]+IMG_W),int(p[1])),4)


            # показываем соответствие если оба контура нарисованы
            if pts1_norm and pts2_norm:
                for p1,p2 in zip(pts1_norm,pts2_norm):
                    pygame.draw.line(screen,(200,200,0),
                                     (int(p1[0]*IMG_W),int(p1[1]*IMG_H)),
                                     (int(IMG_W+p2[0]*IMG_W),int(p2[1]*IMG_H)),1)

        pygame.display.flip()
        clock.tick(30)
    pygame.quit()


if __name__ == "__main__":
    main()