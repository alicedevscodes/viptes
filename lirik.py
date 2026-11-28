#!/usr/bin/env python3
"""Animasi teks ketikan di terminal, lanjut animasi hati & kembang api."""
import os
import random
import shutil
import sys
import time

# Isi sendiri: (waktu_mulai, waktu_selesai, teks), dalam detik sejak script dijalankan.
LINES = [
    (0.0, 3.0, "JANGANKAN ANHAR!"),
    (3.0, 5.5, "CEWEK TOBRUT PUN KITA GESEK"),
]

REVEAL_SECONDS = 1.7
TICK = 0.03
CURSOR_CHAR = "|"
BLUE = "\x1b[94m"
RESET = "\x1b[0m"
HIDE_CURSOR = "\x1b[?25l"
SHOW_CURSOR = "\x1b[?25h"
HOME = "\x1b[H"

HEART_COLORS = ["\x1b[95m", "\x1b[91m", "\x1b[93m", "\x1b[96m"]
SPARK_COLORS = ["\x1b[91m", "\x1b[93m", "\x1b[92m", "\x1b[96m", "\x1b[95m", "\x1b[97m"]


def term_size():
    size = shutil.get_terminal_size(fallback=(80, 24))
    return size.columns, max(size.lines - 1, 10)


def visible_text(start, end, text, t):
    elapsed = t - start
    reveal_window = min(REVEAL_SECONDS, max(end - start, 0.01))
    ratio = min(1.0, max(0.0, elapsed / reveal_window))
    count = int(len(text) * ratio)
    typed = text[:count]
    blink_on = int(t * 2) % 2 == 0
    if count < len(text) or blink_on:
        typed += CURSOR_CHAR
    return typed


def redraw(text):
    sys.stdout.write("\x1b[2K\r" + BLUE + text + RESET)
    sys.stdout.flush()


def run_line(start, end, text, start_wall):
    last_shown = None
    while True:
        t = time.monotonic() - start_wall
        if t >= end:
            break
        shown = visible_text(start, end, text, t)
        if shown != last_shown:
            redraw(shown)
            last_shown = shown
        time.sleep(TICK)
    redraw(text)
    print()


def render_grid(grid, width, height):
    rows = []
    for y in range(height):
        row = "".join(grid[y][x] or " " for x in range(width))
        rows.append(row)
    sys.stdout.write(HOME + "\n".join(rows))
    sys.stdout.flush()


def play_hearts(duration=3.0, fps=20):
    width, height = term_size()
    hearts = []
    start_wall = time.monotonic()
    while time.monotonic() - start_wall < duration:
        if random.random() < 0.5:
            hearts.append({
                "x": random.randint(0, width - 1),
                "y": float(height - 1),
                "speed": random.uniform(0.4, 1.1),
                "color": random.choice(HEART_COLORS),
            })
        grid = [[None] * width for _ in range(height)]
        alive = []
        for h in hearts:
            h["y"] -= h["speed"]
            if h["y"] >= 0:
                grid[int(h["y"])][h["x"]] = h["color"] + "\u2665" + RESET
                alive.append(h)
        hearts = alive
        render_grid(grid, width, height)
        time.sleep(1 / fps)


def play_fireworks(duration=4.0, fps=25):
    width, height = term_size()
    particles = []
    start_wall = time.monotonic()
    next_launch = 0.0
    while time.monotonic() - start_wall < duration:
        now = time.monotonic() - start_wall
        if now >= next_launch:
            cx = random.randint(width // 4, width * 3 // 4)
            cy = random.randint(2, height // 2)
            color = random.choice(SPARK_COLORS)
            for _ in range(24):
                angle = random.uniform(0, 6.283)
                speed = random.uniform(0.3, 1.4)
                particles.append({
                    "x": float(cx), "y": float(cy),
                    "dx": speed * (0.6 - random.random()) * 2,
                    "dy": speed * (0.6 - random.random()) * 2,
                    "life": random.uniform(0.8, 1.6),
                    "color": color,
                    "char": random.choice(["*", "+", "x", "."]),
                })
            next_launch = now + random.uniform(0.5, 1.0)

        grid = [[None] * width for _ in range(height)]
        alive = []
        for p in particles:
            p["x"] += p["dx"]
            p["y"] += p["dy"] + 0.05
            p["life"] -= 1 / fps
            if p["life"] > 0 and 0 <= int(p["x"]) < width and 0 <= int(p["y"]) < height:
                grid[int(p["y"])][int(p["x"])] = p["color"] + p["char"] + RESET
                alive.append(p)
        particles = alive
        render_grid(grid, width, height)
        time.sleep(1 / fps)


def main():
    if not LINES:
        sys.exit("LINES masih kosong, isi dulu di bagian atas script.")

    sys.stdout.write(HIDE_CURSOR)
    os.system("clear")
    start_wall = time.monotonic()
    try:
        for start, end, text in LINES:
            while time.monotonic() - start_wall < start:
                time.sleep(TICK)
            run_line(start, end, text, start_wall)

        time.sleep(0.4)
        os.system("clear")
        play_hearts()
        os.system("clear")
        play_fireworks()
        os.system("clear")
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write(SHOW_CURSOR)
        print()


if __name__ == "__main__":
    main()