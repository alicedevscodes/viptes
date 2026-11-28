#!/usr/bin/env python3
"""Animasi teks ketikan di terminal, tiap baris selesai lanjut ke baris baru."""
import os
import sys
import time

# Isi sendiri: (waktu_mulai, waktu_selesai, teks), dalam detik sejak script dijalankan.
# Sesuaikan waktunya dengan tempo lagu aslinya.
LINES = [
    (0.0, 4.0, "Kamu segalanya"),
    (4.0, 8.0, "Tak terpisah oleh waktu"),
    (8.0, 15.0, "Biarkan bumi menolak ku tetap cinta kamu"),
    (15.0, 17.0, "Biar mama mu tak suka"),
    (17.0, 19.0, "Papa mu juga melarang"),
    (19.0, 21.0, "Walaudunia menolak ku tak takut"),
    (21.0, 25.0, "Tetap ku katakan kucinta dirimu"),
]

REVEAL_SECONDS = 1.2   # lama animasi ketik per baris sebelum teks penuh ditahan
TICK = 0.03            # kehalusan update (detik)
CURSOR_CHAR = "|"
BLUE = "\x1b[94m"
RESET = "\x1b[0m"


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
    redraw(text)       # pastikan teks final penuh tanpa kursor berkedip
    print()            # commit baris ini, lanjut ke baris baru


def main():
    if not LINES:
        sys.exit("LINES masih kosong, isi dulu di bagian atas script.")

    os.system("clear")
    start_wall = time.monotonic()
    try:
        for start, end, text in LINES:
            while time.monotonic() - start_wall < start:
                time.sleep(TICK)
            run_line(start, end, text, start_wall)
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()