#!/usr/bin/env python3
"""Rasterise DejaVu Sans Mono into GFXfont headers for LovyanGFX.

Usage: python3 tools/genfonts.py > include/fonts.h
"""
from PIL import ImageFont

DIR = '/usr/share/fonts/truetype/dejavu/'
FONTS = [
    ('Mono14', 'DejaVuSansMono.ttf', 14, '%'),
    ('Mono16', 'DejaVuSansMono.ttf', 16, None),
    ('Mono18', 'DejaVuSansMono.ttf', 18, None),
    ('Mono20', 'DejaVuSansMono.ttf', 20, None),
    ('Mono22', 'DejaVuSansMono.ttf', 22, None),
    ('Mono24', 'DejaVuSansMono.ttf', 24, None),
    ('Mono26', 'DejaVuSansMono.ttf', 26, None),
    ('Mono30', 'DejaVuSansMono.ttf', 30, None),
    ('MonoBold72', 'DejaVuSansMono-Bold.ttf', 72, 'Done'),
]


def gen(name, file, size, only):
    font = ImageFont.truetype(DIR + file, size)
    first, last = (min(map(ord, only)), max(map(ord, only))) if only else (32, 126)
    ascent, descent = font.getmetrics()
    bitmap, glyphs = bytearray(), []
    for code in range(first, last + 1):
        ch = chr(code)
        adv = round(font.getlength(ch))
        if only and ch not in only:
            glyphs.append((len(bitmap), 0, 0, adv, 0, 0))
            continue
        mask, offset = font.getmask2(ch, mode="L")
        w, h = mask.size
        bits, acc, n = bytearray(), 0, 0
        for y in range(h):
            for x in range(w):
                acc = (acc << 1) | (1 if mask.getpixel((x, y)) >= 110 else 0)
                n += 1
                if n == 8:
                    bits.append(acc)
                    acc, n = 0, 0
        if n:
            bits.append(acc << (8 - n))
        glyphs.append((len(bitmap), w, h, adv, offset[0], offset[1] - ascent))
        bitmap += bits
    out = [f'static const uint8_t {name}Bitmaps[] PROGMEM = {{']
    for i in range(0, len(bitmap), 16):
        out.append('  ' + ', '.join(f'0x{b:02X}' for b in bitmap[i:i + 16]) + ',')
    out.append('};')
    out.append(f'static const lgfx::GFXglyph {name}Glyphs[] PROGMEM = {{')
    for g in glyphs:
        out.append('  {%d, %d, %d, %d, %d, %d},' % g)
    out.append('};')
    out.append(f'static const lgfx::GFXfont {name}((uint8_t *){name}Bitmaps, (lgfx::GFXglyph *){name}Glyphs, {first}, {last}, {ascent + descent});')
    return '\n'.join(out)


print('#pragma once\n#include <LovyanGFX.hpp>\n')
for f in FONTS:
    print(gen(*f))
    print()
