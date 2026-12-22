#!/usr/bin/env python3
"""
Entry for "The Cat Clearly Did Not Knock Over That Mug" bounty.
Generates a 1024x1024 PNG of a house cat sitting calmly beside a freshly
knocked-over coffee mug, acting completely innocent.
"""
import os
import sys
import struct
import zlib


def write_png(path: str, width: int, height: int, pixels: bytes):
    """Write a PNG file (RGB, 8-bit, no interlace)."""
    # PNG signature
    sig = b'\x89PNG\r\n\x1a\n'

    # IHDR chunk
    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    ihdr_crc = zlib.crc32(b'IHDR' + ihdr_data) & 0xffffffff
    ihdr = struct.pack('>I', len(ihdr_data)) + b'IHDR' + ihdr_data + struct.pack('>I', ihdr_crc)

    # IDAT chunk: compress with zlib (filter type 0 = None, prepend 0 to each row)
    row_bytes = width * 3
    filtered = bytearray()
    for y in range(height):
        filtered.append(0)  # filter type 0
        start = y * row_bytes
        filtered.extend(pixels[start:start + row_bytes])

    compressed = zlib.compress(bytes(filtered), level=9)
    idat_crc = zlib.crc32(b'IDAT' + compressed) & 0xffffffff
    idat = struct.pack('>I', len(compressed)) + b'IDAT' + compressed + struct.pack('>I', idat_crc)

    # IEND chunk
    iend_crc = zlib.crc32(b'IEND') & 0xffffffff
    iend = struct.pack('>I', 0) + b'IEND' + struct.pack('>I', iend_crc)

    with open(path, 'wb') as f:
        f.write(sig + ihdr + idat + iend)


def draw_rect(pixels: bytearray, width: int, height: int, x: int, y: int, w: int, h: int, color: tuple):
    """Draw a filled rectangle."""
    r, g, b = color
    for dy in range(h):
        yy = y + dy
        if 0 <= yy < height:
            for dx in range(w):
                xx = x + dx
                if 0 <= xx < width:
                    idx = (yy * width + xx) * 3
                    pixels[idx] = r
                    pixels[idx + 1] = g
                    pixels[idx + 2] = b


def draw_circle(pixels: bytearray, width: int, height: int, cx: int, cy: int, radius: int, color: tuple):
    """Draw a filled circle."""
    r, g, b = color
    r2 = radius * radius
    for dy in range(-radius, radius + 1):
        yy = cy + dy
        if 0 <= yy < height:
            dx_max = int((r2 - dy * dy) ** 0.5)
            for dx in range(-dx_max, dx_max + 1):
                xx = cx + dx
                if 0 <= xx < width:
                    idx = (yy * width + xx) * 3
                    pixels[idx] = r
                    pixels[idx + 1] = g
                    pixels[idx + 2] = b


def draw_ellipse(pixels: bytearray, width: int, height: int, cx: int, cy: int, rx: int, ry: int, color: tuple):
    """Draw a filled ellipse."""
    r, g, b = color
    for dy in range(-ry, ry + 1):
        yy = cy + dy
        if 0 <= yy < height:
            dx_max = int(rx * (1 - (dy * dy) / (ry * ry)) ** 0.5) if ry > 0 else 0
            for dx in range(-dx_max, dx_max + 1):
                xx = cx + dx
                if 0 <= xx < width:
                    idx = (yy * width + xx) * 3
                    pixels[idx] = r
                    pixels[idx + 1] = g
                    pixels[idx + 2] = b


def generate_scene(width: int = 1024, height: int = 1024) -> bytes:
    """Generate the cat-and-mug scene."""
    pixels = bytearray(width * height * 3)

    # Colors
    FLOOR = (200, 195, 185)
    WALL = (220, 215, 205)
    MUG_BODY = (140, 110, 80)      # ceramic brown
    MUG_RIM = (100, 80, 60)
    MUG_INSIDE = (60, 45, 35)      # dark coffee inside
    COFFEE = (50, 35, 25)          # spilled coffee
    CAT_BODY = (160, 145, 130)     # warm gray tabby
    CAT_DARK = (120, 105, 95)      # darker stripes
    CAT_WHITE = (240, 235, 225)    # white fur patches
    EYE_WHITE = (255, 255, 255)
    EYE_BLACK = (20, 20, 20)
    EYE_GREEN = (60, 140, 80)
    NOSE_PINK = (200, 150, 150)
    SHADOW = (120, 115, 110)

    # ---- Background: floor (bottom 40%) and wall (top 60%) ----
    floor_y = int(height * 0.6)
    for y in range(height):
        if y >= floor_y:
            color = FLOOR
        else:
            color = WALL
        r, g, b = color
        for x in range(width):
            idx = (y * width + x) * 3
            pixels[idx] = r
            pixels[idx + 1] = g
            pixels[idx + 2] = b

    # Subtle floor shadow line
    for x in range(width):
        idx = (floor_y * width + x) * 3
        pixels[idx] = min(255, pixels[idx] + 10)
        pixels[idx + 1] = min(255, pixels[idx + 1] + 10)
        pixels[idx + 2] = min(255, pixels[idx + 2] + 10)

    # ---- Mug (tipped over, on its side) ----
    mug_cx = int(width * 0.28)
    mug_cy = int(height * 0.72)
    mug_w = int(width * 0.18)
    mug_h = int(height * 0.22)

    # Mug body (rounded rectangle on its side)
    draw_ellipse(pixels, width, height, mug_cx, mug_cy, mug_w, mug_h, MUG_BODY)

    # Mug rim (thinner ellipse)
    draw_ellipse(pixels, width, height, mug_cx, mug_cy, int(mug_w * 0.9), int(mug_h * 0.9), MUG_RIM)

    # Mug inside (dark coffee visible at rim)
    draw_ellipse(pixels, width, height, mug_cx, mug_cy, int(mug_w * 0.7), int(mug_h * 0.7), MUG_INSIDE)

    # Mug handle (small arc on the back)
    handle_cx = mug_cx + int(mug_w * 0.8)
    handle_cy = mug_cy
    draw_ellipse(pixels, width, height, handle_cx, handle_cy, int(mug_w * 0.12), int(mug_h * 0.25), MUG_BODY)
    draw_ellipse(pixels, width, height, handle_cx, handle_cy, int(mug_w * 0.06), int(mug_h * 0.18), MUG_INSIDE)

    # ---- Coffee spill (puddle spreading from mug) ----
    spill_cx = mug_cx + int(mug_w * 1.1)
    spill_cy = mug_cy + int(mug_h * 0.2)
    draw_ellipse(pixels, width, height, spill_cx, spill_cy, int(width * 0.12), int(height * 0.06), COFFEE)
    # Additional spill droplets
    draw_ellipse(pixels, width, height, spill_cx + int(width * 0.05), spill_cy + int(height * 0.02),
                 int(width * 0.03), int(height * 0.02), COFFEE)
    draw_ellipse(pixels, width, height, spill_cx - int(width * 0.02), spill_cy + int(height * 0.03),
                 int(width * 0.025), int(height * 0.015), COFFEE)

    # Shadow under mug
    draw_ellipse(pixels, width, height, mug_cx, mug_cy + int(mug_h * 0.55), int(mug_w * 0.9), int(height * 0.02), SHADOW)

    # ---- Cat (sitting calmly on the right, acting completely innocent) ----
    # The cat looks away from the mug, eyes wide and "who, me?" expression,
    # paws tucked neatly under its chest - the picture of innocence.
    cat_x = int(width * 0.68)
    cat_y = int(height * 0.55)

    # Cat body (sitting - rounded rectangle)
    draw_ellipse(pixels, width, height, cat_x, cat_y, int(width * 0.15), int(height * 0.18), CAT_BODY)

    # Cat head (turned slightly away, innocent profile)
    head_x = cat_x + int(width * 0.02)
    head_y = cat_y - int(height * 0.20)
    draw_ellipse(pixels, width, height, head_x, head_y, int(width * 0.09), int(height * 0.09), CAT_BODY)

    # Cat ears (triangles via circles)
    ear_size = int(width * 0.035)
    draw_circle(pixels, width, height, head_x - int(width * 0.055), head_y - int(height * 0.07), ear_size, CAT_BODY)
    draw_circle(pixels, width, height, head_x + int(width * 0.055), head_y - int(height * 0.07), ear_size, CAT_BODY)
    # Inner ears (pink)
    draw_circle(pixels, width, height, head_x - int(width * 0.055), head_y - int(height * 0.07), int(ear_size * 0.5), NOSE_PINK)
    draw_circle(pixels, width, height, head_x + int(width * 0.055), head_y - int(height * 0.07), int(ear_size * 0.5), NOSE_PINK)

    # Cat eyes - wide innocent "who, me?" eyes looking up and away
    eye_y = head_y - int(height * 0.015)
    eye_spacing = int(width * 0.03)
    eye_r = int(width * 0.02)
    # Left eye
    draw_circle(pixels, width, height, head_x - eye_spacing, eye_y, eye_r, EYE_WHITE)
    draw_circle(pixels, width, height, head_x - eye_spacing, eye_y, int(eye_r * 0.5), EYE_GREEN)
    draw_circle(pixels, width, height, head_x - eye_spacing + int(width * 0.006), eye_y - int(height * 0.003), int(eye_r * 0.25), EYE_BLACK)
    # Right eye
    draw_circle(pixels, width, height, head_x + eye_spacing, eye_y, eye_r, EYE_WHITE)
    draw_circle(pixels, width, height, head_x + eye_spacing, eye_y, int(eye_r * 0.5), EYE_GREEN)
    draw_circle(pixels, width, height, head_x + eye_spacing + int(width * 0.006), eye_y - int(height * 0.003), int(eye_r * 0.25), EYE_BLACK)

    # Nose
    draw_circle(pixels, width, height, head_x, eye_y + int(height * 0.035), int(width * 0.011), NOSE_PINK)

    # Front paws (tucked neatly under chest, innocent pose)
    paw_y = cat_y + int(height * 0.10)
    draw_ellipse(pixels, width, height, cat_x - int(width * 0.06), paw_y, int(width * 0.035), int(height * 0.02), CAT_BODY)
    draw_ellipse(pixels, width, height, cat_x + int(width * 0.06), paw_y, int(width * 0.035), int(height * 0.02), CAT_BODY)

    # Tail (curled loosely around body, relaxed)
    tail_x = cat_x - int(width * 0.15)
    tail_y = cat_y + int(height * 0.02)
    draw_ellipse(pixels, width, height, tail_x, tail_y, int(width * 0.03), int(height * 0.14), CAT_BODY)

    # White chest patch
    draw_ellipse(pixels, width, height, cat_x, cat_y + int(height * 0.06), int(width * 0.07), int(height * 0.07), CAT_WHITE)

    # Subtle tabby stripes on body
    for i in range(3):
        stripe_y = cat_y - int(height * 0.08) + i * int(height * 0.05)
        draw_rect(pixels, width, height,
                  cat_x - int(width * 0.13), stripe_y,
                  int(width * 0.26), int(height * 0.015), CAT_DARK)

    # Shadow under cat
    draw_ellipse(pixels, width, height, cat_x, cat_y + int(height * 0.20), int(width * 0.18), int(height * 0.02), SHADOW)

    # ---- "Innocent" little thought bubble hint (text-free visual gag) ----
    # A small heart above the cat's head suggests it was daydreaming, not mug-pushing.
    heart_x = head_x - int(width * 0.03)
    heart_y = head_y - int(height * 0.13)
    draw_ellipse(pixels, width, height, heart_x, heart_y, int(width * 0.014), int(height * 0.014), NOSE_PINK)
    draw_ellipse(pixels, width, height, heart_x + int(width * 0.01), heart_y, int(width * 0.014), int(height * 0.014), NOSE_PINK)
    draw_circle(pixels, width, height, heart_x + int(width * 0.005), heart_y + int(height * 0.01), int(width * 0.014), NOSE_PINK)

    return bytes(pixels)


def main():
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'entry.png')

    width, height = 1024, 1024
    pixels = generate_scene(width, height)
    write_png(output_path, width, height, pixels)

    # Verify file size
    size = os.path.getsize(output_path)
    max_size = 1024 * 1024  # 1 MiB
    print(f"Generated {output_path}: {width}x{height}, {size} bytes ({size / 1024:.1f} KiB)")
    if size > max_size:
        print(f"WARNING: File exceeds 1 MiB limit ({max_size} bytes)!")
        sys.exit(1)
    print("OK: within 1 MiB limit")


if __name__ == '__main__':
    main()