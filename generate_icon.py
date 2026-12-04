#!/usr/bin/env python3
"""Generate Stone Giants' mod menu icon: a peak giant standing front-on and
filling the frame, arms hanging to its boulder fists, eyes lit, emerald ore
showing in its chest, a mountain range behind and the rubble of its outcrop
round its shins.

The giant is drawn from its own Pandorical model and skin, one pixel to a
model unit, which is the scale its texture is painted at: every cube's front
face is cut from the entity texture by box UV and laid down far to near, each
part (head, body, arms, legs) ringed in a dark rim so the limbs stand apart
from the chest the way the game's shading parts them. Its eyes, a white pixel
and a gold iris each, are picked out a step brighter and a pixel bigger so
they read at 32px; the ore is a piece of vanilla emerald ore, the ore its
outcrop shows on its front.

Pure stdlib PNG reader and writer (zlib + struct) so it runs without Pillow,
the same script generated art approach as the rest of the suite. Deterministic:
re-running produces identical bytes. Source pixels are read straight out of the
vanilla Minecraft jar (and the mod's own textures) and scaled nearest
neighbour, never smoothed.

Usage: python3 generate_icon.py [path/to/minecraft.jar]
"""

import json
import glob
import os
import struct
import sys
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "src/main/resources/assets/stone-giants-justfatlard/icon.png")

CLEAR = (0, 0, 0, 0)
_JAR = None


def minecraft_version():
    """The version this mod targets, so the icon is cut from the same jar the
    mod is built against rather than whatever happens to be cached."""
    path = os.path.join(HERE, "gradle.properties")
    if not os.path.exists(path):
        return None
    for line in open(path):
        key, sep, value = line.partition("=")
        if sep and key.strip() == "minecraft_version":
            return value.strip()
    return None


def find_jar():
    """Loom caches the remapped Minecraft jars after a build; that is where the
    vanilla art comes from. Override with an argument or $MINECRAFT_JAR."""
    global _JAR
    if _JAR:
        return _JAR
    if len(sys.argv) > 1:
        _JAR = sys.argv[1]
        return _JAR
    if os.environ.get("MINECRAFT_JAR"):
        _JAR = os.environ["MINECRAFT_JAR"]
        return _JAR
    cache = os.path.expanduser("~/.gradle/caches/fabric-loom")
    names = ("minecraft-merged.jar", "minecraft-client.jar")
    found = []
    version = minecraft_version()
    if version:
        for name in names:
            found += glob.glob(os.path.join(cache, version, name))
    if not found:
        for name in names:
            found += glob.glob(os.path.join(cache, "*", name))
    if not found:
        sys.exit("no cached Minecraft jar found: build the mod once, "
                 "or pass a jar path as the first argument")
    _JAR = max(found, key=os.path.getmtime)
    return _JAR


def vanilla(name):
    """Read assets/minecraft/textures/<name> out of the vanilla jar."""
    with zipfile.ZipFile(find_jar()) as jar:
        return decode_png(jar.read("assets/minecraft/textures/" + name))


def decode_png(data):
    """Minimal PNG reader: no interlacing, every colour type and bit depth
    vanilla actually ships. Returns rows of RGBA tuples."""
    pos = 8
    idat = b""
    width = height = depth = ctype = None
    palette = trns = None
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if tag == b"IHDR":
            width, height, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
            assert interlace == 0, "interlaced PNG not supported"
        elif tag == b"PLTE":
            palette = body
        elif tag == b"tRNS":
            trns = body
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break

    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    stride = (width * channels * depth + 7) // 8
    step = max(1, (channels * depth) // 8)
    raw = zlib.decompress(idat)
    out = bytearray(stride * height)
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        filt = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if filt == 1:
            for i in range(step, stride):
                line[i] = (line[i] + line[i - step]) & 0xFF
        elif filt == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif filt == 3:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif filt == 4:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                b = prev[i]
                c = prev[i - step] if i >= step else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out[y * stride:(y + 1) * stride] = line
        prev = line

    pixels = []
    if depth < 8:
        per = 8 // depth
        mask = (1 << depth) - 1
        for y in range(height):
            base = y * stride
            row = []
            for x in range(width):
                i = x * channels
                value = (out[base + i // per] >> (8 - depth * (i % per + 1))) & mask
                if ctype == 3:
                    r, g, b = palette[value * 3:value * 3 + 3]
                    a = trns[value] if trns and value < len(trns) else 255
                    row.append((r, g, b, a))
                else:
                    v = value * 255 // mask
                    row.append((v, v, v, 255))
            pixels.append(row)
        return pixels

    for y in range(height):
        base = y * stride
        row = []
        for x in range(width):
            i = base + x * channels
            if ctype == 6:
                row.append(tuple(out[i:i + 4]))
            elif ctype == 2:
                row.append((out[i], out[i + 1], out[i + 2], 255))
            elif ctype == 4:
                row.append((out[i], out[i], out[i], out[i + 1]))
            elif ctype == 0:
                row.append((out[i], out[i], out[i], 255))
            else:
                r, g, b = palette[out[i] * 3:out[i] * 3 + 3]
                a = trns[out[i]] if trns and out[i] < len(trns) else 255
                row.append((r, g, b, a))
        pixels.append(row)
    return pixels


def write_png(path, pixels):
    """pixels: rows of RGBA tuples."""
    height = len(pixels)
    width = len(pixels[0])
    raw = b"".join(b"\x00" + b"".join(bytes(px) for px in row) for row in pixels)

    def chunk(tag, body):
        c = tag + body
        return struct.pack(">I", len(body)) + c + struct.pack(">I", zlib.crc32(c))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%dx%d)" % (path, width, height))


def scale(pixels, n):
    """Nearest neighbour only: these are pixel textures, never smooth them."""
    return [[px for px in row for _ in range(n)] for row in pixels for _ in range(n)]

def shade(px, factor):
    return (min(255, int(px[0] * factor)), min(255, int(px[1] * factor)),
            min(255, int(px[2] * factor)), px[3])



def mod_texture(name):
    """Read one of the mod's own textures, under its assets/<id>/textures/."""
    with open(os.path.join(HERE, "src/main/resources/assets/stone-giants-justfatlard/textures/" + name), "rb") as f:
        return decode_png(f.read())


def paste(canvas, sprite, left, top):
    """Lay a sprite on the canvas, its transparent pixels left out."""
    for y, row in enumerate(sprite):
        for x, px in enumerate(row):
            if px[3] > 0 and 0 <= top + y < len(canvas) and 0 <= left + x < len(canvas[0]):
                canvas[top + y][left + x] = px


def crop(pixels, left, top, width, height):
    return [row[left:left + width] for row in pixels[top:top + height]]


def solid(width, height, colour):
    return [[colour] * width for _ in range(height)]


def outline(canvas, colour):
    """A one pixel rim round everything opaque, so a shape holds its edge when
    the mod menu draws the icon at 32px."""
    h, w = len(canvas), len(canvas[0])
    out = [row[:] for row in canvas]
    for y in range(h):
        for x in range(w):
            if canvas[y][x][3]:
                continue
            if any(0 <= y + dy < h and 0 <= x + dx < w and canvas[y + dy][x + dx][3]
                   for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                out[y][x] = colour
    return out




ASSETS = os.path.join(HERE, "src/main/resources/assets/stone-giants-justfatlard")
SKY = (0x8C, 0xB8, 0xEC, 0xFF)
RANGE_COLOUR = (0x74, 0x9A, 0xCC, 0xFF)
RIM = (0x14, 0x14, 0x18, 0xFF)

# Heights of the range behind it, from the bottom, per 8px column.
RANGE = (48, 56, 66, 74, 64, 56, 50, 58, 68, 78, 70, 62, 54, 48, 56, 64)

def glow(px):
    top = max(px[:3]) or 1
    return (px[0] * 255 // top, px[1] * 255 // top, px[2] * 255 // top, 255)


def light_eyes(skin, face):
    """The giants have eyes: a white pixel and a coloured iris each, on the
    head's front face. Pick them out a step brighter, an iris wide either side
    of the white and a row deeper, so they still show as two lights at 32px."""
    fx, fy, w, h = face
    eyes = []
    for y in range(fy, fy + h):
        for x in range(fx, fx + w):
            if skin[y][x][:3] == (0xE8, 0xE8, 0xDE):
                inward = 1 if x < fx + w // 2 else -1
                eyes.append((x, y, inward, skin[y][x + inward]))
    for x, y, inward, iris in eyes:
        for dy in (0, 1):
            skin[y + dy][x] = (0xFF, 0xFF, 0xF4, 0xFF) if dy == 0 else glow(iris)
            skin[y + dy][x + inward] = glow(iris)
            skin[y + dy][x - inward] = glow(iris)


def front_view(giant):
    """The giant in its rest pose seen straight from the front, one pixel to a
    model unit. Each cube shows its front face, which box UV puts at
    (u + depth, v + depth), width by height; mirrored cubes flip it. Each part
    (head, body, arms, legs) is laid down whole and ringed in RIM, the furthest
    part first, so the limbs hold apart from the body as they do in the game's
    light and shade.

    Returns the sprite and the model x and y of its top left corner."""
    with open(os.path.join(ASSETS, "pandorical/entity_models/%s.json" % giant)) as f:
        model = json.load(f)
    skin = mod_texture("entity/%s.png" % giant)
    head = model["parts"]["head"]["cubes"][0]
    (w, h, d), (u, v) = head["size"], head["uv"]
    light_eyes(skin, (u + d, v + d, w, h))

    parts = []
    for name, part in model["parts"].items():
        px, py, pz = part["pivot"]
        faces = []
        for cube in part["cubes"]:
            (ox, oy, oz), (w, h, d), (u, v) = cube["origin"], cube["size"], cube["uv"]
            face = crop(skin, u + d, v + d, w, h)
            if cube.get("mirror"):
                face = [row[::-1] for row in face]
            faces.append((-(pz + oz), px + ox, py + oy, face))
        faces.sort(key=lambda f: f[0])  # furthest first: the front is -z
        parts.append((max(f[0] for f in faces), faces))
    parts.sort(key=lambda p: p[0])
    every = [f for _, faces in parts for f in faces]
    left = min(f[1] for f in every)
    top = min(f[2] for f in every)
    right = max(f[1] + len(f[3][0]) for f in every)
    bottom = max(f[2] + len(f[3]) for f in every)
    sprite = [[CLEAR] * (right - left + 2) for _ in range(bottom - top + 2)]
    for _, faces in parts:
        layer = [[CLEAR] * len(sprite[0]) for _ in sprite]
        for _, x, y, face in faces:
            paste(layer, face, x - left + 1, y - top + 1)
        paste(sprite, outline(layer, RIM), 0, 0)
    return sprite, left - 1, top - 1


def tile(texture, width, height, factor=1.0):
    return [[shade(texture[y % 16][x % 16], factor) for x in range(width)] for y in range(height)]


def build_icon():
    giant, left, top = front_view("peak_giant")
    # Emerald ore, which shows on its outcrop's front, in its chest (the chest
    # cube runs model x -32..32, y -74..-38; the head covers it to y -62).
    ore = vanilla("block/emerald_ore.png")
    paste(giant, crop(ore, 2, 2, 12, 12), -6 - left, -60 - top)

    canvas = solid(128, 128, SKY)
    for column, height in enumerate(RANGE):
        for y in range(128 - height, 128):
            for x in range(column * 8, column * 8 + 8):
                canvas[y][x] = RANGE_COLOUR
    # Model x 0 down the middle, the peak behind its head 3px from the top.
    paste(canvas, giant, 64 + left, 3)

    # The rubble of the outcrop it lay as, round its shins: stone and the
    # calcite its brow is made of, a block (sixteen units) to 16px.
    ground = [[CLEAR] * 128 for _ in range(128)]
    blocks = [vanilla("block/stone.png"), vanilla("block/calcite.png")]
    for i, bx in enumerate(range(-6, 128, 16)):
        paste(ground, tile(blocks[i % 2], 16, 16, 0.85), bx, 112 + (4 if i % 2 else 0))
    paste(canvas, outline(ground, RIM), 0, 0)
    return canvas


if __name__ == "__main__":
    icon = build_icon()
    assert len(icon) == 128 and len(icon[0]) == 128, "mod menu icons are 128x128"
    write_png(OUT, icon)
