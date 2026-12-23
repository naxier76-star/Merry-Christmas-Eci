# Dua manusia salju (versi web, untuk pygbag)
import asyncio
import math
import random
import pygame

pygame.init()
window = pygame.display.set_mode((720, 1280))
W, H = window.get_size()
S = min(W / 400, H / 560)
size = (int(400 * S), int(500 * S))
ox, oy = (W - size[0]) // 2, (H - size[1]) // 2
layer = pygame.Surface(size, pygame.SRCALPHA)

# grid karakter: tiap kotak jadi satu huruf
COLS = 96
cw = max(4, int(min(W / COLS, H / 150)))
ch = int(cw * 1.4)
ROWS = int(COLS * 500 / 400 * cw / ch)
gx = (W - COLS * cw) // 2
font = pygame.font.Font(None, int(ch * 1.35))
cache = {}

def cell(r, g, b):
    key = (r // 24, g // 24, b // 24)
    if key not in cache:
        c = [min(255, v * 24 + 12) for v in key]
        img = pygame.Surface((cw, ch))
        img.fill([int(v * .5) for v in c])          # latar redup
        lum = sum(c) / 765
        letter = ":+=*%#&@"[min(7, int(lum * 8))]
        text = font.render(letter, True, [min(255, v + 45) for v in c])
        img.blit(text, text.get_rect(center=(cw / 2, ch / 2)))
        cache[key] = img
    return cache[key]

def P(x, y):
    return (x * S, y * S)

def circle(x, y, r, c):
    pygame.draw.circle(layer, c, P(x, y), r * S)

def poly(pts, c):
    pygame.draw.polygon(layer, c, [P(*p) for p in pts])

def line(pts, c, w):
    for a, b in zip(pts, pts[1:]):
        pygame.draw.line(layer, c, P(*a), P(*b), max(1, int(w * S)))
    for p in pts:                       # ujung membulat
        circle(p[0], p[1], w / 2, c)

def ball(x, y, r):                      # bola salju dengan gradasi
    for i in range(14):
        f = i / 13
        c = (int(120 + 135 * f), int(169 + 86 * f), int(208 + 47 * f))
        circle(x - r * .3 * f, y - r * .35 * f, r * (1 - .85 * f), c)

def heart(x, y, s, c):
    pts = []
    for i in range(40):
        a = i / 40 * math.tau
        hx = 16 * math.sin(a) ** 3
        hy = 13 * math.cos(a) - 5 * math.cos(2*a) - 2 * math.cos(3*a) - math.cos(4*a)
        pts.append((x + hx * s / 14, y - hy * s / 14))
    poly(pts, c)

def pine(x, y, s):
    for i in range(4):
        b, w = y - i * s * .5, s * (1 - i * .18)
        poly([(x - w, b), (x, b - s), (x + w, b)], (31, 143, 114))
        line([(x - w*.8, b - 3), (x, b - s*.45), (x + w*.8, b - 3)], (205, 238, 230), 3)

def ease(v):
    v = max(0, min(1, v))
    return 1 - (1 - v) ** 3

def snowman(x, t, girl):
    dark = (23, 32, 46)
    roll = ease(t / 1.8)
    ball(x + (1 if girl else -1) * (1 - roll) * 200, 365, 58)
    if t > 1.8:
        ball(x, 285 - (1 - ease((t - 1.8) / .8)) * 300, 43)
    if t <= 2.6:
        return
    y = 215 - (1 - ease((t - 2.6) / .8)) * 250
    ball(x, y, 35)
    if t < 3.6:
        return
    circle(x - 11, y - 8, 4, dark)
    circle(x + 11, y - 8, 4, dark)
    poly([(x, y - 1), (x + (-18 if girl else 18), y + 4), (x, y + 7)], (255, 138, 42))
    for i in range(-2, 3):
        circle(x + i * 5, y + 17 - i * i, 1.8, dark)
    for i in range(3):
        if girl:
            heart(x, 270 + i * 17, 5, (240, 96, 154))
        else:
            circle(x, 270 + i * 17, 4.5, dark)
    if t > 5.6:
        a, b = ((255, 111, 174), (255, 169, 205)) if girl else ((216, 58, 58), (47, 158, 90))
        line([(x - 27, y + 29), (x, y + 36), (x + 27, y + 29)], a, 13)
        line([(x + 14, y + 35), (x + 18, y + 78)], a, 13)
        for i in range(3):
            line([(x + 11, y + 45 + i*12), (x + 22, y + 44 + i*12)], b, 4)
    if t > 6.6:
        top = y - 28 - (1 - ease((t - 6.6) / .7)) * 200
        if girl:
            for e in (-1, 1):
                circle(x + e * 27, top - 18, 15, (255, 124, 180))
                circle(x + e * 27, top - 18, 7, (255, 196, 221))
            poly([(x + 33 * math.cos(math.pi + i * math.pi / 20),
                   top + 5 + 33 * math.sin(math.pi + i * math.pi / 20)) for i in range(21)], (255, 124, 180))
            line([(x - 32, top + 5), (x + 32, top + 5)], (255, 196, 221), 9)
        else:
            poly([(x-22, top-38), (x+22, top-38), (x+22, top+2), (x-22, top+2)], (53, 69, 122))
            poly([(x-22, top-10), (x+22, top-10), (x+22, top), (x-22, top)], (216, 58, 58))
            line([(x - 33, top + 3), (x + 33, top + 3)], (53, 69, 122), 8)

snow = [[random.random() * W, random.random() * H, random.uniform(.6, 2), random.uniform(.6, 1.8)]
        for _ in range(170)]
ucapan = pygame.font.Font(None, int(44 * S)).render("Merry Christmas mbul", True, (255, 212, 94))
async def main():
    clock = pygame.time.Clock()
    start = pygame.time.get_ticks()
    running = True
    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                running = False
            if e.type == pygame.MOUSEBUTTONDOWN:      # sentuh untuk mengulang
                start = pygame.time.get_ticks()
        t = (pygame.time.get_ticks() - start) / 1000

        layer.fill((0, 0, 0, 0))
        circle(342, 62, 27, (238, 240, 216))
        circle(333, 55, 6, (212, 215, 189))
        for x, y, s in ((22, 370, 42), (58, 345, 27), (382, 372, 45), (342, 343, 25)):
            pine(x, y, s)
        for x in (110, 290):
            pygame.draw.ellipse(layer, (213, 232, 246), (*P(x - 95, 405), *P(190, 30)))
        snowman(110, t, False)
        snowman(290, t, True)
        if t > 4.2:
            a, sway = ease(t - 4.2), math.sin(t * 2) * 3
            brown = (154, 100, 56)
            for x, d in ((110, 1), (290, -1)):
                line([(x - d*35, 275), (x - d*75, 245 + sway)], brown, 7)
                line([(x + d*35, 275), (x + d*(35 + 55*a), 275 + (25 + sway)*a)], brown, 7)
            if a == 1:
                circle(200, 300 + sway, 9, (240, 96, 154))
            if t > 5.2:
                for i in range(3):
                    p = ((t - 5.2) * .35 + i / 3) % 1
                    heart(200 + math.sin(p*7 + i) * 10, 270 - p*170,
                          14 * math.sin(p * math.pi), (255, 79, 134))

        window.fill((6, 10, 20))
        for f in snow:
            f[1] = (f[1] + f[3]) % H
            pygame.draw.circle(window, (207, 224, 245), (f[0], f[1]), f[2] * S)
        small = pygame.transform.scale(layer, (COLS, ROWS))
        for i in range(COLS):
            for j in range(ROWS):
                r, g, b, alpha = small.get_at((i, j))
                if alpha > 128:
                    window.blit(cell(r, g, b), (gx + i * cw, oy + j * ch))
        ucapan.set_alpha(int(255 * ease((t - 7.5) / 1.5)))
        window.blit(ucapan, ucapan.get_rect(center=(W // 2, oy + int(485 * S))))
        pygame.display.flip()
        clock.tick(30)
        await asyncio.sleep(0)    # wajib supaya browser tidak macet

asyncio.run(main())
