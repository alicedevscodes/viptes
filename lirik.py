#!/usr/bin/env python3
"""Animasi teks ketikan di terminal, lanjut animasi hati & kembang api emoji."""
import math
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
CLEAR_ALL = "\x1b[2J\x1b[H"

HEART_EMOJIS = ["❤️", "💕", "💖", "💘", "😍"]
FIREWORK_BURST = "🎆"
SPARKS = ["✨", "💥", "⭐"]


def term_size():
    size = shutil.get_terminal_size(fallback=(80, 24))
    return size.columns, max(size.lines - 2, 10)


def goto(row, col):
    sys.stdout.write(f"\x1b[{row};{col}H")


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


def play_hearts(duration=3.0, fps=12):
    width, height = term_size()
    hearts = []
    start_wall = time.monotonic()
    while time.monotonic() - start_wall < duration:
        if random.random() < 0.6:
            hearts.append({
                "x": random.randint(2, width - 2),
                "y": float(height),
                "speed": random.uniform(0.8, 2.0),
                "emoji": random.choice(HEART_EMOJIS),
            })
        sys.stdout.write(CLEAR_ALL)
        alive = []
        for h in hearts:
            h["y"] -= h["speed"]
            if h["y"] >= 1:
                goto(int(h["y"]), h["x"])
                sys.stdout.write(h["emoji"])
                alive.append(h)
        hearts = alive
        sys.stdout.flush()
        time.sleep(1 / fps)


def play_fireworks(duration=4.0, fps=12):
    width, height = term_size()
    start_wall = time.monotonic()
    next_launch = 0.0
    bursts = []
    while time.monotonic() - start_wall < duration:
        now = time.monotonic() - start_wall
        if now >= next_launch:
            bursts.append({
                "cx": random.randint(width // 4, width * 3 // 4),
                "cy": random.randint(3, height // 2),
                "age": 0.0,
            })
            next_launch = now + random.uniform(0.6, 1.1)

        sys.stdout.write(CLEAR_ALL)
        alive = []
        for b in bursts:
            b["age"] += 1 / fps
            radius = b["age"] * 6
            if radius > 8:
                continue
            alive.append(b)
            if b["age"] < 1 / fps * 2:
                goto(b["cy"], b["cx"])
                sys.stdout.write(FIREWORK_BURST)
            points = 10
            for i in range(points):
                angle = (2 * math.pi / points) * i
                x = int(b["cx"] + radius * math.cos(angle))
                y = int(b["cy"] + radius * 0.5 * math.sin(angle))
                if 1 <= x <= width and 1 <= y <= height:
                    goto(y, x)
                    sys.stdout.write(random.choice(SPARKS))
        bursts = alive
        sys.stdout.flush()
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
        play_hearts()
        play_fireworks()
        sys.stdout.write(CLEAR_ALL)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write(SHOW_CURSOR)
        print()


if __name__ == "__main__":
    main()