import math
import pygame
import random

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("L-система")

WHITE = (255, 255, 255)
GREEN = (34, 139, 34)
DARK = (0, 0, 0)


# --- L-система ---

# Несколько грамматик на выбор
GRAMMARS = {
    "bush": {
        "axiom": "F",
        "rules": {"F": "FF+[+F-F-F]-[-F+F+F]"},
        "angle": 22.5,
        "depth": 4,
        "step": 8,
    },
    "fern": {
        "axiom": "X",
        "rules": {"X": "F+[[X]-X]-F[-FX]+X", "F": "FF"},
        "angle": 25,
        "depth": 5,
        "step": 6,
    },
}


def build_string(axiom, rules, depth):
    s = axiom
    for _ in range(depth):
        s = "".join(rules.get(c, c) for c in s)
    return s


def draw_lsystem(string, angle_deg, step, start_x, start_y, start_angle):
    x, y = start_x, start_y
    angle = start_angle
    stack = []
    leaves = []

    for cmd in string:
        if cmd == "F":
            nx = x + step * math.cos(math.radians(angle))
            ny = y - step * math.sin(math.radians(angle))
            pygame.draw.line(screen, WHITE, (round(x), round(y)), (round(nx), round(ny)))
            x, y = nx, ny
        elif cmd == "+":
            angle += angle_deg
        elif cmd == "-":
            angle -= angle_deg
        elif cmd == "[":
            stack.append((x, y, angle))
        elif cmd == "]":
            leaves.append((round(x), round(y)))
            x, y, angle = stack.pop()

    for lx, ly in leaves:
        r = random.randint(2, 4)
        pygame.draw.circle(screen, GREEN, (lx, ly), r)

current = "bush"
grammar = GRAMMARS[current]
s = build_string(grammar["axiom"], grammar["rules"], grammar["depth"])

screen.fill(DARK)
draw_lsystem(s, grammar["angle"], grammar["step"], 400, 580, 90)
pygame.display.set_caption(f"L-система: {current}  (пробел — сменить)")
pygame.display.flip()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_SPACE:
                current = "fern" if current == "bush" else "bush"
                grammar = GRAMMARS[current]
                s = build_string(grammar["axiom"], grammar["rules"], grammar["depth"])
                screen.fill(DARK)
                draw_lsystem(s, grammar["angle"], grammar["step"], 400, 580, 90)
                pygame.display.set_caption(f"L-система: {current}  (пробел — сменить)")
                pygame.display.flip()

pygame.quit()