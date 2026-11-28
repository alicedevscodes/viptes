#!/usr/bin/env python3
"""Animasi teks ketikan langsung di terminal, tersinkron waktu nyata (real-time)."""
import os
import sys
import time

# Isi sendiri: (waktu_mulai, waktu_selesai, teks), dalam detik sejak script dijalankan.
# Sesuaikan waktunya dengan tempo lagu aslinya.
LINES = [
    (0.0, 4.0, "baris pertama di sini"),
    (4.0, 8.0, "baris kedua di sini"),
    (8.0, 12.0, "baris ketiga di sini"),
]

REVEAL_SECONDS = 1.8   # lama animasi ketik per baris sebelum teks penuh ditahan
TICK = 0.03            # kehalusan update (detik)
CURSOR_CHAR = "|"


def active_line(t):
    for start, end, text in LINES:
        if start <= t < end:
            return start, end, text
    return None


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


def clear_line():
    sys.stdout.write("\x1b[2K\r")
    sys.stdout.flush()


def main():
    if not LINES:
        sys.exit("LINES masih kosong, isi dulu di bagian atas script.")

    total = LINES[-1][1]
    os.system("clear")
    start_wall = time.monotonic()
    last_shown = None
    try:
        while True:
            t = time.monotonic() - start_wall
            if t > total:
                break
            hit = active_line(t)
            shown = visible_text(*hit, t) if hit else ""
            if shown != last_shown:
                clear_line()
                sys.stdout.write(shown)
                sys.stdout.flush()
                last_shown = shown
            time.sleep(TICK)
    except KeyboardInterrupt:
        pass
    finally:
        print()


if __name__ == "__main__":
    main()