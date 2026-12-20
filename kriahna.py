import tkinter as tk
import math
import random

WIDTH, HEIGHT = 900, 600
BG_COLOR = "#03050a"

# Colors
GOLD = "#ffd700"
CRIMSON = "#ff2a55"
CYAN = "#00d2ff"
SKY_BLUE = "#38bdf8"
CREASE_BLUE = "#0284c7"
TEAL = "#10b981"
LIGHT_CYAN = "#e0f2fe"
WHITE = "#ffffff"


def quad_bezier(p0, p1, p2, steps):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((x, y))
    return pts


def cubic_bezier(p0, p1, p2, p3, steps):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        x = ((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] +
             3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0])
        y = ((1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] +
             3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1])
        pts.append((x, y))
    return pts


def line_points(p0, p1, steps):
    return [
        (p0[0] + (p1[0] - p0[0]) * (i / steps), p0[1] + (p1[1] - p0[1]) * (i / steps))
        for i in range(steps + 1)
    ]


class Particle:
    def __init__(self, canvas, target_x, target_y, color, size=2.2):
        self.canvas = canvas
        self.base_x = target_x
        self.base_y = target_y
        self.x = random.uniform(0, WIDTH)
        self.y = random.uniform(0, HEIGHT)
        self.size = size
        self.angle = random.uniform(0, math.pi * 2)
        self.speed = random.uniform(0.03, 0.06)
        self.density = random.uniform(10, 24)
        self.id = canvas.create_oval(
            self.x - size, self.y - size, self.x + size, self.y + size,
            fill=color, outline=""
        )

    def update(self, mouse_x, mouse_y):
        self.angle += self.speed
        float_x = math.cos(self.angle) * 1.2
        float_y = math.sin(self.angle) * 1.2

        old_x, old_y = self.x, self.y

        if mouse_x is not None and mouse_y is not None:
            dx = mouse_x - self.x
            dy = mouse_y - self.y
            dist = math.hypot(dx, dy)
            repel_radius = 85

            if 0 < dist < repel_radius:
                force = (repel_radius - dist) / repel_radius
                self.x -= (dx / dist) * force * self.density
                self.y -= (dy / dist) * force * self.density
                self.canvas.move(self.id, self.x - old_x, self.y - old_y)
                return

        target_x = self.base_x + float_x
        target_y = self.base_y + float_y
        self.x += (target_x - self.x) * 0.1
        self.y += (target_y - self.y) * 0.1
        self.canvas.move(self.id, self.x - old_x, self.y - old_y)


def build_krishna_particles(canvas):
    particles = []
    cx, cy = WIDTH // 2, HEIGHT // 2 + 25

    def add_stroke(points, color, thickness=2, size=2.2):
        for px, py in points:
            for _ in range(thickness):
                ox = random.uniform(-2.0, 2.0)
                oy = random.uniform(-2.0, 2.0)
                particles.append(Particle(canvas, cx + px + ox, cy + py + oy, color, size))

    def add_filled_circle(center_x, center_y, radius, color, count):
        for _ in range(count):
            r = radius * math.sqrt(random.random())
            theta = random.uniform(0, 2 * math.pi)
            px = center_x + r * math.cos(theta)
            py = center_y + r * math.sin(theta)
            particles.append(Particle(canvas, cx + px, cy + py, color, 2.0))

    # 1. Urdhva Pundra (Tilak)
    tilak_left = line_points((-22, -165), (-18, -45), 35)
    tilak_curve = quad_bezier((-18, -45), (0, -25), (18, -45), 20)
    tilak_right = line_points((18, -45), (22, -165), 35)
    add_stroke(tilak_left + tilak_curve + tilak_right, GOLD, thickness=2, size=2.2)

    # Inner Crimson Kumkum Flame
    for y in range(-155, -48, 4):
        progress = (y + 155) / 107.0
        half_width = math.sin(progress * math.pi) * 8
        for x in range(int(-half_width), int(half_width) + 1, 3):
            particles.append(Particle(canvas, cx + x, cy + y, CRIMSON, 2.1))

    # 2. Left (-1) and Right (+1) Lotus Eyes & Eyebrows
    for side in (-1, 1):
        def mirror(pts):
            return [(x * side, y) for x, y in pts]

        # Arched Eyebrow
        brow = quad_bezier((45, -35), (135, -90), (255, -25), 55)
        add_stroke(mirror(brow), CYAN, thickness=3, size=2.2)

        # Upper Eyelid + Winged Kajal
        upper_lid = cubic_bezier((45, 25), (95, -28), (190, -28), (242, 15), 60)
        kajal_wing = quad_bezier((242, 15), (262, 10), (276, 0), 20)
        kajal_return = quad_bezier((276, 0), (255, 22), (235, 26), 20)
        add_stroke(mirror(upper_lid + kajal_wing + kajal_return), SKY_BLUE, thickness=2, size=2.1)

        # Lower Eyelid
        lower_lid = cubic_bezier((235, 26), (180, 62), (95, 58), (45, 25), 55)
        add_stroke(mirror(lower_lid), SKY_BLUE, thickness=2, size=2.0)

        # Upper Eyelid Crease
        crease = quad_bezier((62, 6), (145, -34), (228, 4), 40)
        add_stroke(mirror(crease), CREASE_BLUE, thickness=1, size=1.8)

        # Iris, Pupil & Catchlight
        iris_x, iris_y = 145 * side, 16
        add_filled_circle(iris_x, iris_y, 30, TEAL, 110)
        add_filled_circle(iris_x, iris_y, 13, LIGHT_CYAN, 50)
        add_filled_circle(iris_x - (9 * side), iris_y - 9, 4.5, WHITE, 15)

    return particles


def main():
    root = tk.Tk()
    root.title("Krishna Eyes - Particle Art")
    root.resizable(False, False)

    canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg=BG_COLOR, highlightthickness=0)
    canvas.pack()

    particles = build_krishna_particles(canvas)
    mouse = {"x": None, "y": None}

    def on_mouse_move(event):
        mouse["x"], mouse["y"] = event.x, event.y

    def on_mouse_leave(event):
        mouse["x"], mouse["y"] = None, None

    def on_space(event):
        for p in particles:
            old_x, old_y = p.x, p.y
            p.x = random.uniform(0, WIDTH)
            p.y = random.uniform(0, HEIGHT)
            canvas.move(p.id, p.x - old_x, p.y - old_y)

    canvas.bind("<Motion>", on_mouse_move)
    canvas.bind("<Leave>", on_mouse_leave)
    root.bind("<space>", on_space)

    def animate():
        for p in particles:
            p.update(mouse["x"], mouse["y"])
        root.after(16, animate)

    animate()
    root.mainloop()


if __name__ == "__main__":
    main()
