"""Zombie villager outfits that mods forgot: a villager type or profession without a zombie_villager texture shows the
black and purple missing texture as soon as such a villager is turned into a zombie.

Texture                                                       needed by
legendarymonuments zombie_villager/type/traditional           Legendary Monuments (traditional village)
lumymon zombie_villager/profession/<region>_cartographer      LumyMon

The art is original and generated here (both mods forbid reuse of their textures): same theme as the living villager,
worn and torn. Layout is the vanilla 64x64 zombie villager sheet, binary alpha. build() writes the PNGs, check() asserts.
"""
import json
import os
import random

from PIL import Image

# box: u, v, width, height, depth (ZombieVillagerModel)
BODY, ROBE, ARM, LEG = (16, 20, 8, 12, 6), (0, 38, 8, 20, 6), (44, 22, 4, 12, 4), (0, 22, 4, 12, 4)
HAT, BRIM = (32, 0, 8, 10, 8), (30, 47, 16, 16, 1)

# ramps, dark to light
INDIGO = [(17, 19, 33), (25, 29, 48), (35, 41, 65), (48, 56, 84), (66, 76, 105), (92, 102, 128)]
LINEN = [(84, 82, 70), (112, 109, 94), (141, 137, 119), (168, 163, 143), (192, 187, 167), (212, 208, 190)]
ASH = [(38, 39, 44), (53, 54, 60), (70, 71, 77), (89, 90, 95), (108, 109, 112), (128, 128, 129)]
LEATHER = [(35, 23, 17), (49, 33, 24), (66, 45, 32), (84, 58, 41), (104, 74, 52), (127, 93, 66)]
GOLD = [(96, 62, 20), (150, 104, 34), (206, 158, 58)]
REGIONS = {
    'kanto': [(58, 12, 18), (86, 17, 22), (118, 24, 27), (150, 35, 34), (180, 53, 46), (206, 82, 68)],
    'johto': [(16, 24, 66), (22, 34, 92), (30, 48, 121), (42, 66, 150), (62, 90, 175), (94, 121, 197)],
    'hoenn': [(12, 48, 30), (17, 68, 40), (24, 91, 51), (36, 115, 64), (57, 139, 81), (90, 163, 106)],
    'sinnoh': [(72, 22, 52), (100, 31, 71), (131, 43, 91), (161, 60, 112), (187, 84, 134), (208, 116, 158)],
}
MOSS = (74, 82, 44)  # grime, mixed into worn cloth
INK = (22, 19, 24)


def sides(box):
    """Wrap-around strip of a box: x0, y0, total width, height (right, front, left, back)."""
    u, v, w, h, d = box
    return u, v + d, 2 * (w + d), h


class Sheet:
    def __init__(self, seed):
        self.im = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        self.rng = random.Random(seed)

    def put(self, x, y, rgb):
        self.im.putpixel((x, y), (*rgb, 255))

    def clear(self, x, y):
        self.im.putpixel((x, y), (0, 0, 0, 0))

    def cloth(self, box, ramp, length=None, tear=0, skip=(), top=True, dirt=0.25, start=0):
        """Folded cloth around a box, from row start to length with a torn hem; skip = strip columns left open."""
        u, v, w, h, d = box
        x0, y0, n, _ = sides(box)
        length = h if length is None else length
        rng = self.rng
        fold = [0.0] * n
        x = rng.randrange(2)
        while x < n:  # each fold is a dark crease with a lit ridge beside it
            fold[x] -= 1.1
            fold[(x + 1) % n] += 0.8
            x += rng.choice((2, 3, 3, 4))
        for edge in (0, d, d + w, 2 * d + w):  # box corners sit in shade
            fold[edge] -= 0.35
        ends, cut = [], rng.randint(0, tear)
        for _ in range(n):
            cut = max(0, min(tear, cut + rng.choice((-2, -1, 0, 1, 2))))
            ends.append(length - cut)
        for x in range(n):
            if x in skip:
                continue
            for y in range(start, ends[x]):
                t = (y - start) / max(1, length - start)
                shade = 3.2 + fold[x] * (0.45 + 0.75 * t) - 1.3 * t + rng.uniform(-0.45, 0.45)
                if y == start:
                    shade += 0.5
                if tear and y == ends[x] - 1:
                    shade -= 1.0
                rgb = ramp[max(0, min(5, round(shade)))]
                if rng.random() < dirt * t * 1.6:
                    rgb = tuple(round(a * 0.62 + b * 0.38) for a, b in zip(rgb, MOSS))
                self.put(x0 + x, y0 + y, rgb)
        if top:
            for y in range(d):
                for x in range(w):
                    self.put(u + d + x, v + y, ramp[max(0, min(5, round(3 + rng.uniform(-0.9, 0.6))))])

    def col(self, box, x, y):
        """Sheet position of a strip column / row."""
        x0, y0, _, _ = sides(box)
        return x0 + x, y0 + y

    def rags(self, box, holes):
        """Holes torn in the cloth, with a dark rim above."""
        for x, y in holes:
            px = self.col(box, x, y)
            above = (px[0], px[1] - 1)
            self.clear(*px)
            r, g, b, a = self.im.getpixel(above)
            if a:
                self.put(*above, (r * 2 // 3, g * 2 // 3, b * 2 // 3))


def neckline(s, box, depth, trim):
    """V neck on the front face (skin shows through) with a trim on both edges."""
    d = box[4]
    for y in range(depth):
        half = 2 - y * 2 // depth
        for x in range(3 - half, 5 + half):
            s.clear(*s.col(box, d + x, y))
        s.put(*s.col(box, d + 2 - half, y), trim[4])
        s.put(*s.col(box, d + 5 + half, y), trim[3])
    s.put(*s.col(box, d + 3, depth), trim[3])
    s.put(*s.col(box, d + 4, depth), trim[4])
    for y in range(box[4]):  # neck opening on the top face
        for x in (3, 4):
            if y >= 3:
                s.clear(box[0] + d + x, box[1] + y)


def band(s, box, rows, ramp, skip=()):
    for k, y in enumerate(rows):
        for x in range(sides(box)[2]):
            if x not in skip:
                s.put(*s.col(box, x, y), ramp[max(0, min(5, 3 - k + (x * 7 + y) % 3 - 1))])


def open_coat(s, ramp, trim, length, tear):
    """Coat on the robe box: open at the front, trimmed along the opening."""
    d = ROBE[4]
    s.cloth(ROBE, ramp, length, tear, skip=range(d + 2, d + 6))
    for x in (d + 1, d + 6):
        for y in range(length - 1):
            if s.im.getpixel(s.col(ROBE, x, y))[3]:
                s.put(*s.col(ROBE, x, y), trim[3 if y % 5 else 2] if y < length // 2 else trim[2 if y % 4 else 1])
    for y in range(ROBE[4]):  # the top face is open too, the body shows
        for x in range(2, 6):
            s.clear(ROBE[0] + d + x, ROBE[1] + y)


def traditional():
    s = Sheet('traditional')
    s.cloth(BODY, LINEN)
    neckline(s, BODY, 5, LINEN)
    d = BODY[4]
    for k in range(4):  # the wrap closes left over right
        s.put(*s.col(BODY, d + 4 - k // 2, 5 + k), LINEN[1])
    band(s, BODY, (8, 9, 10), INDIGO)
    for x, y, c in ((2, 8, 4), (3, 9, 5), (2, 10, 3), (4, 9, 2), (3, 10, 4)):  # sash knot
        s.put(*s.col(BODY, d + x, y), INDIGO[c])
    s.cloth(LEG, ASH, 10, 3, dirt=0.4)
    for x in range(sides(LEG)[2]):  # straw sandals: sole, ankle rope, toe straps
        s.put(*s.col(LEG, x, 11), LEATHER[3 + x % 2])
        s.put(*s.col(LEG, x, 9), LINEN[1 + x % 2])
    for x in (LEG[4] + 1, LEG[4] + 2):
        s.put(*s.col(LEG, x, 10), LINEN[2])
    open_coat(s, INDIGO, LINEN, 19, 5)
    back = 2 * ROBE[4] + ROBE[2]
    for y, row in enumerate(('.##.', '#..#', '#..#', '.##.')):  # crest on the back
        for x, c in enumerate(row):
            if c == '#':
                s.put(*s.col(ROBE, back + 2 + x, 3 + y), LINEN[4 - y // 2])
    s.rags(ROBE, [(back + 5, 11), (back + 6, 11), (back + 5, 12), (3, 13), (3, 14)])
    s.cloth(ARM, INDIGO, 9, 4)
    return s.im


def cartographer(region):
    s = Sheet('cartographer')
    ramp = REGIONS[region]
    s.cloth(BODY, LEATHER)
    neckline(s, BODY, 4, LINEN)
    d = BODY[4]
    band(s, BODY, (8, 9), [INK] + LEATHER[:5])
    for x, y, c in ((3, 8, 2), (4, 8, 1), (3, 9, 1), (4, 9, 0)):  # buckle
        s.put(*s.col(BODY, d + x, y), GOLD[c])
    s.cloth(LEG, LEATHER, 12, 0, start=8, top=False, dirt=0.4)  # boots
    s.cloth(ARM, LEATHER, 9, 3)
    band(s, ARM, (1, 2), ramp)
    open_coat(s, ramp, LEATHER, 17, 5)
    back = 2 * ROBE[4] + ROBE[2]
    for k in range(8):  # satchel strap across the back
        s.put(*s.col(ROBE, back + k, 1 + k), LEATHER[4])
        s.put(*s.col(ROBE, back + k, 2 + k), LEATHER[1])
    for y, c in enumerate((4, 5, 3, 1)):  # rolled map across the back, tied in the middle
        for x in range(8):
            s.put(*s.col(ROBE, back + x, 10 + y), LINEN[max(0, c - 2 * (x in (0, 7)))])
        s.put(*s.col(ROBE, back + 3, 10 + y), LEATHER[max(0, c - 1)])
    for x in range(8):
        s.put(*s.col(ROBE, back + x, 14), ramp[0])
    # cap: crown on the hat box, visor on the front edge of the brim plate
    s.cloth(HAT, ramp, 5, 0, dirt=0.3)
    band(s, HAT, (4,), [INK] + ramp[:5])
    f = HAT[4]
    for y, row in enumerate((' wWWw ', 'wWGgWw', 'wwgdww', ' vvvv ')):  # pale front panel with a brass compass
        for x, c in enumerate(row):
            if c != ' ':
                s.put(*s.col(HAT, f + 1 + x, y), {'W': LINEN[5], 'w': LINEN[4], 'v': LINEN[2], 'G': GOLD[2], 'g': GOLD[1],
                                                 'd': GOLD[0]}[c])
    u, v = BRIM[0], BRIM[1]
    for y in range(4):
        for x in range(8):
            if y == 3 and x in (0, 7) or (x, y) == (5, 3):  # rounded, one bite out of the edge
                continue
            for side in (u + 1 + 4, u + 18 + 4):
                s.put(side + x, v + 13 + y, ramp[(4 - y if side < 48 else 1) - (x in (0, 7))])
    for x in range(1, 7):
        if x != 5:
            s.put(u + 17 + 4 + x, v, ramp[1])
    return s.im


TEXTURES = {'legendarymonuments': {'type/traditional': traditional}}
TEXTURES['lumymon'] = {f'profession/{r}_cartographer': (lambda r=r: cartographer(r)) for r in REGIONS}


def path(pack, ns, name):
    return os.path.join(pack, 'assets', ns, 'textures', 'entity', 'zombie_villager', *name.split('/')) + '.png'


def build(pack, write_json):
    for ns, names in TEXTURES.items():
        for name, draw in names.items():
            out = path(pack, ns, name)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            draw().save(out)
            if name.startswith('profession/'):  # the cap replaces the hat of the villager type below it
                write_json(out + '.mcmeta', {'villager': {'hat': 'full'}})


def check(pack):
    for ns, names in TEXTURES.items():
        for name in names:
            png = path(pack, ns, name)
            im = Image.open(png)
            assert im.size == (64, 64) and im.mode == 'RGBA', f'{png}: must be 64x64 RGBA'
            assert set(im.getchannel('A').tobytes()) == {0, 255}, f'{png}: alpha must be binary, with cloth on it'
            if name.startswith('profession/'):
                with open(png + '.mcmeta', encoding='utf-8') as f:
                    assert json.load(f) == {'villager': {'hat': 'full'}}, f'{png}.mcmeta: hat must be full'
            print(f'ok  zombie villager  {ns}:{name}')
