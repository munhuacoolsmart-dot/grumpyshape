import turtle
import math
import time
import random
import os

# --- 1. SYSTEM SETUP ---
SCORE_FILE = "grumpy_scores.txt"

def get_scores():
    if not os.path.exists(SCORE_FILE): return [0]*5
    with open(SCORE_FILE, "r") as f:
        scores = [int(line.strip()) for line in f.readlines()]
        return sorted(scores, reverse=True)[:5]

def save_score(new_score):
    scores = get_scores()
    scores.append(new_score)
    scores = sorted(scores, reverse=True)[:5]
    with open(SCORE_FILE, "w") as f:
        for s in scores: f.write(f"{s}\n")

screen = turtle.Screen()
screen.setup(800, 500)
screen.bgcolor("#1a1a2e")
screen.tracer(0)

# UI Elements
ui = turtle.Turtle()
ui.hideturtle()
ui.color("white")
ui.penup()

def draw_ui(current_score, wind):
    ui.clear()
    ui.goto(-380, 210)
    ui.write(f"SCORE: {current_score}", font=("Courier", 18, "bold"))
    ui.goto(0, 210)
    direction = ">>>" if wind > 0 else "<<<"
    ui.write(f"WIND {direction} {abs(wind):.1f}", align="center", font=("Courier", 14, "italic"))

# --- 2. THE ACTORS ---
bird = turtle.Turtle()
bird.shape("circle")
bird.color("#e94560")
bird.penup()
bird.goto(-300, -180)

# Trajectory Dots
dots = [turtle.Turtle() for _ in range(8)]
for d in dots:
    d.shape("circle"); d.shapesize(0.2, 0.2); d.color("white"); d.penup(); d.hideturtle()

# Blocks
blocks = []
def create_block(x, y, t="normal"):
    b = turtle.Turtle(); b.shape("square"); b.shapesize(2, 2); b.penup(); b.goto(x, y); b.active = True; b.type = t
    b.color("#ff9f1c" if t=="tnt" else "#0f3460"); return b

# Build Tower
blocks.append(create_block(250, -180))
blocks.append(create_block(250, -140, "tnt"))
blocks.append(create_block(250, -100))
blocks.append(create_block(210, -180))

# --- 3. PHYSICS ENGINE ---
score = 0
wind = random.uniform(-1.5, 1.5)
is_dragging = False

def handle_collapse():
    for _ in range(3):
        for b in blocks:
            if b.active and b.ycor() > -180:
                under = False
                for o in blocks:
                    if o != b and o.active and abs(o.xcor()-b.xcor()) < 5 and 0 < (b.ycor()-o.ycor()) <= 45:
                        under = True
                if not under: b.sety(b.ycor()-40)

def explode(x, y):
    global score
    screen.bgcolor("#e94560"); screen.update(); time.sleep(0.05); screen.bgcolor("#1a1a2e")
    for b in blocks:
        if b.active and math.sqrt((b.xcor()-x)**2 + (b.ycor()-y)**2) < 120:
            b.active = False; b.hideturtle(); score += 50
    handle_collapse()

def fire(v, angle):
    global score, wind
    t = 0
    start_x, start_y = bird.xcor(), bird.ycor()
    while bird.ycor() >= -210 and bird.xcor() < 400:
        t += 0.15
        vx = (v * math.