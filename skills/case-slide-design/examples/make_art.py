#!/usr/bin/env python3
"""make_art.py: vẽ tranh minh họa phẳng cho các deck mẫu (tự vẽ bằng code, không dùng ảnh của ai).

    python make_art.py            -> ghi vào examples/img/
"""
import os

from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img')
K = 2   # vẽ gấp đôi rồi thu nhỏ cho mịn


def mix(a, b, t):
    a, b = ([int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in (a, b))
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


class Art:
    def __init__(self, w, h, top, bottom):
        self.w, self.h = w, h
        self.im = Image.new('RGB', (w * K, h * K))
        self.d = ImageDraw.Draw(self.im)
        for y in range(h * K): self.d.line([(0, y), (w * K, y)], fill=mix(top, bottom, y / h / K))

    def r(self, x, y, w, h, c, rad=0): self.d.rounded_rectangle([x * K, y * K, (x + w) * K, (y + h) * K], rad * K, fill='#' + c)
    def o(self, x, y, r, c, ry=None): self.d.ellipse([(x - r) * K, (y - (ry or r)) * K, (x + r) * K, (y + (ry or r)) * K], fill='#' + c)
    def p(self, pts, c): self.d.polygon([(x * K, y * K) for x, y in pts], fill='#' + c)
    def l(self, pts, c, w): self.d.line([(x * K, y * K) for x, y in pts], fill='#' + c, width=w * K, joint='curve')

    def save(self, name):
        self.im.resize((self.w, self.h), Image.LANCZOS).save(os.path.join(OUT, name + '.png'), optimize=True)


def person(a, cx, base, s, shirt, skin='E8B48C', hair='2A211E', long=False):
    """Người bán thân, không có nét mặt."""
    a.p([(cx - 150 * s, base), (cx - 120 * s, base - 190 * s), (cx - 45 * s, base - 235 * s), (cx + 45 * s, base - 235 * s), (cx + 120 * s, base - 190 * s), (cx + 150 * s, base)], shirt)
    if long: a.r(cx - 92 * s, base - 440 * s, 184 * s, 250 * s, hair, 80 * s)
    a.r(cx - 30 * s, base - 280 * s, 60 * s, 70 * s, skin, 20 * s)
    a.o(cx, base - 345 * s, 72 * s, skin, 86 * s)
    a.d.pieslice([(cx - 82 * s) * K, (base - 450 * s) * K, (cx + 82 * s) * K, (base - 280 * s) * K], 180, 360, fill='#' + hair)


def truck(name='truck', sky=('DCE8F7', 'AFC7E8'), body='1F4E9E', acc='F28C28'):
    a = Art(790, 1120, *sky)
    a.o(600, 230, 90, 'FFFFFF')
    for x, w, h in ((40, 150, 330), (210, 190, 430), (430, 140, 280), (590, 170, 380)):
        a.r(x, 800 - h, w, h, '8FAED6')
        for i in range(3):
            for j in range(int(h / 90)): a.r(x + 20 + i * (w - 30) / 3, 830 - h + j * 80, 24, 36, 'DCE8F7')
    a.r(0, 800, 790, 320, '34435E')
    for x in range(0, 790, 160): a.r(x + 20, 970, 90, 12, 'FFFFFF')
    a.r(90, 560, 400, 270, 'FFFFFF', 14)
    a.r(90, 680, 400, 60, body)
    a.p([(505, 640), (620, 640), (690, 740), (690, 830), (505, 830)], body)
    a.p([(530, 662), (610, 662), (655, 735), (530, 735)], 'CFE3FA')
    a.r(200, 600, 180, 50, acc, 10)
    for x in (190, 400, 610):
        a.o(x, 845, 52, '1B2333')
        a.o(x, 845, 24, 'C9D3E2')
    a.save(name)


def leaves(name='leaves', sky=('EAF2E4', 'BFD8C2'), g='2F6B4F', acc='E4572E'):
    a = Art(790, 1120, *sky)
    a.o(560, 260, 130, acc)
    a.p([(0, 760), (260, 560), (520, 740), (790, 580), (790, 1120), (0, 1120)], '7FAE8B')
    a.p([(0, 900), (330, 720), (790, 900), (790, 1120), (0, 1120)], g)
    a.l([(395, 1010), (395, 420)], '1D4633', 16)
    for i, y in enumerate((900, 790, 680, 570, 470)):
        s = 1 - i * .12
        for q in (-1, 1): a.p([(395, y), (395 + q * 90 * s, y - 110 * s), (395 + q * 230 * s, y - 120 * s), (395 + q * 140 * s, y - 20 * s)], ('3F8A64', '5BA67D')[(i + (q > 0)) % 2])
    for x in (110, 660):
        a.r(x - 8, 820, 16, 150, '1D4633')
        a.o(x, 790, 66, '4C9670')
    a.save(name)


def bars(name='bars', sky=('E6EEF7', 'BCD0E8'), c='173A6B', acc='F28C28'):
    a = Art(790, 1120, *sky)
    for y in range(200, 1000, 130): a.r(80, y, 630, 3, 'FFFFFF')
    hs = (180, 260, 230, 370, 480, 620)
    for i, h in enumerate(hs): a.r(95 + i * 103, 940 - h, 70, h, acc if i == 5 else c, 8)
    pts = [(130 + i * 103, 880 - h) for i, h in enumerate(hs)]
    a.l(pts, 'FFFFFF', 10)
    for p in pts:
        a.o(*p, 17, acc)
        a.o(*p, 8, 'FFFFFF')
    a.r(70, 940, 650, 8, c)
    a.save(name)


def bottle(name='bottle', sky=('1A0714', '5B0A3A'), c='E6007E', acc='C6F432'):
    a = Art(790, 1120, *sky)
    for x, y, r, q in ((130, 220, 90, '6D3BFF'), (680, 330, 120, c), (110, 860, 130, acc), (690, 930, 80, '17A3C9')): a.o(x, y, r, q)
    a.p([(0, 760), (790, 480), (790, 620), (0, 900)], acc)
    a.r(325, 190, 140, 90, 'F4F4F6', 16)
    a.p([(335, 280), (455, 280), (540, 400), (250, 400)], 'F4F4F6')
    a.r(250, 395, 290, 560, 'F4F4F6', 46)
    a.r(250, 520, 290, 260, c)
    a.p([(420, 545), (330, 665), (390, 665), (365, 760), (465, 630), (402, 630)], acc)
    a.r(272, 410, 26, 520, 'FFFFFF', 12)
    a.save(name)


def phone(name='phone', sky=('E9E4FB', 'C5B8F2'), c='4B2BBF', acc='FF8A3D'):
    a = Art(790, 1120, *sky)
    a.o(395, 560, 360, 'FFFFFF')
    a.r(215, 150, 360, 800, '1B1633', 56)
    a.r(234, 178, 322, 744, 'FFFFFF', 40)
    a.r(234, 178, 322, 150, c, 40)
    a.r(234, 260, 322, 70, c)
    a.r(262, 226, 150, 20, 'FFFFFF', 10)
    a.r(262, 262, 220, 34, 'DAD2F7', 12)
    for i in range(3):
        a.r(262, 360 + i * 128, 266, 106, 'F3F0FD', 18)
        a.o(312, 413 + i * 128, 30, (acc, c, '2BB3A3')[i])
        a.r(358, 392 + i * 128, 140, 14, '8B84A8', 7)
        a.r(358, 420 + i * 128, 96, 14, 'CFC9E3', 7)
    a.r(262, 770, 266, 64, acc, 30)
    for x, y, q in ((120, 300, acc), (670, 420, c), (130, 800, '2BB3A3'), (660, 820, acc)): a.o(x, y, 44, q)
    a.save(name)


def people(name='people', sky=('FBEDE3', 'F2C9AE'), cs=('B5384F', '2E6F73', 'E0913A')):
    a = Art(790, 1120, *sky)
    a.o(395, 470, 320, 'FFF7F0')
    person(a, 180, 1010, 1.1, cs[1], 'C98F66')
    person(a, 610, 1010, 1.1, cs[2], 'F0C4A0', '5A3524', True)
    person(a, 395, 1080, 1.35, cs[0], long=True)
    a.r(0, 1060, 790, 60, cs[1])
    a.save(name)


def ship(name='ship', sky=('0E1030', '3B1B6B'), c='7A5CFF', acc='FF5CB8'):
    a = Art(790, 1120, *sky)
    a.o(395, 420, 230, acc)
    for i, y in enumerate(range(440, 660, 34)): a.r(150, y, 490, 6 + i * 2, '2A1758')
    cols = (c, acc, '2BD4D9', 'FFC247')
    for r in range(3):
        for k in range(5): a.r(165 + k * 92, 640 - r * 62, 86, 56, cols[(r * 2 + k) % 4], 4)
    a.p([(90, 705), (700, 705), (630, 850), (170, 850)], 'F2F0FF')
    a.r(585, 520, 70, 185, 'F2F0FF', 6)
    a.r(0, 830, 790, 290, '1B1450')
    for y in (880, 950, 1020): a.l([(x, y + (14 if (x // 66) % 2 else 0)) for x in range(0, 800, 66)], c, 7)
    a.save(name)


def portrait(name, bg, shirt, skin='E8B48C', hair='2A211E', long=False):
    a = Art(760, 1000, *bg)
    a.o(380, 470, 300, 'FFFFFF')
    person(a, 380, 1000, 1.75, shirt, skin, hair, long)
    a.save(name)


def screen(name, c, acc, kind):
    """Màn hình điện thoại cho ô mockup, không có chữ."""
    a = Art(420, 840, 'FFFFFF', 'F4F4F8')
    if kind == 'video':
        a = Art(420, 840, c, '16131F')
        person(a, 210, 840, 1.0, acc, long=True)
        a.p([(180, 330), (180, 430), (262, 380)], 'FFFFFF')
        for y in (470, 550, 630): a.o(378, y, 22, 'FFFFFF')
        a.r(24, 740, 220, 18, 'FFFFFF', 9)
        a.r(24, 772, 150, 14, 'C9C4D8', 7)
    else:
        a.r(0, 0, 420, 150, c)
        a.r(28, 60, 170, 22, 'FFFFFF', 11)
        a.r(28, 100, 250, 20, 'E3DDF2', 10)
        for i in range(4):
            for j in range(3): a.r(28 + j * 124, 190 + i * 104, 112, 88, acc if (i, j) in ((1, 1), (2, 2)) else 'E6E4EE', 14)
        a.r(28, 640, 364, 18, 'CFCBDD', 9)
        a.r(28, 676, 240, 18, 'E1DEEA', 9)
        a.r(28, 742, 364, 66, c, 30)
    a.save(name)


class Cut(Art):
    """Tranh nền trong suốt."""
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new('RGBA', (w * K, h * K), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)


def draw_bottle(a, x, y, s, c, acc, cap='F4F4F6'):
    a.r(x - 24 * s, y - 250 * s, 48 * s, 34 * s, acc, 6 * s)
    a.p([(x - 22 * s, y - 218 * s), (x + 22 * s, y - 218 * s), (x + 52 * s, y - 170 * s), (x - 52 * s, y - 170 * s)], cap)
    a.r(x - 52 * s, y - 172 * s, 104 * s, 172 * s, cap, 16 * s)
    a.r(x - 52 * s, y - 130 * s, 104 * s, 90 * s, c)
    a.p([(x + 8 * s, y - 124 * s), (x - 24 * s, y - 80 * s), (x - 2 * s, y - 80 * s), (x - 10 * s, y - 46 * s), (x + 24 * s, y - 92 * s), (x + 2 * s, y - 92 * s)], acc)


def draw_cup(a, x, y, s, c, acc):
    a.p([(x - 50 * s, y - 130 * s), (x + 50 * s, y - 130 * s), (x + 38 * s, y), (x - 38 * s, y)], 'FFFFFF')
    a.p([(x - 46 * s, y - 92 * s), (x + 46 * s, y - 92 * s), (x + 41 * s, y - 38 * s), (x - 41 * s, y - 38 * s)], c)
    a.r(x - 56 * s, y - 148 * s, 112 * s, 22 * s, acc, 8 * s)


def hero(name, shirt, acc, item, skin='F0C4A0', hair='1B1418', long=True, phones=False):
    """Nhân vật tách nền, một tay giơ đồ vật."""
    a = Cut(900, 1000)
    s, cx, base = 1.75, 400, 1000
    if long: a.r(cx - 100 * s, base - 440 * s, 200 * s, 300 * s, hair, 90 * s)
    a.l([(cx + 105 * s, base - 150 * s), (cx + 190 * s, base - 70 * s), (cx + 190 * s, base - 250 * s)], shirt, 100)
    a.o(cx + 105 * s, base - 150 * s, 50, shirt)
    a.o(cx + 190 * s, base - 70 * s, 50, shirt)
    a.r(cx + 190 * s - 34, base - 300 * s, 68, 90, skin, 26)
    person(a, cx, base, s, shirt, skin, hair)
    a.p([(cx - 45 * s, base - 235 * s), (cx, base - 180 * s), (cx + 45 * s, base - 235 * s), (cx + 26 * s, base - 240 * s), (cx, base - 208 * s), (cx - 26 * s, base - 240 * s)], acc)
    a.r(cx - 150 * s, base - 60 * s, 300 * s, 26 * s, acc)
    if phones:
        a.d.arc([(cx - 92 * s) * K, (base - 470 * s) * K, (cx + 92 * s) * K, (base - 260 * s) * K], 180, 360, fill='#' + acc, width=int(16 * s) * K)
        for q in (-1, 1): a.r(cx + q * 88 * s - 16 * s, base - 380 * s, 32 * s, 66 * s, acc, 14 * s)
    if item == 'bottle': draw_bottle(a, cx + 190 * s, base - 268 * s, 1.45, 'E6007E', 'FFFFFF' if acc == 'E6007E' else acc)
    if item == 'cup': draw_cup(a, cx + 190 * s, base - 272 * s, 1.5, shirt, acc)
    if item == 'phone':
        a.r(cx + 190 * s - 62, base - 430 * s, 124, 230, '1B1633', 20)
        a.r(cx + 190 * s - 52, base - 424 * s, 104, 206, 'FFFFFF', 14)
        a.r(cx + 190 * s - 52, base - 424 * s, 104, 54, acc, 14)
        for i in range(3): a.r(cx + 190 * s - 40, base - 385 * s + i * 42, 80, 28, 'E6E0F8', 8)
    a.im = a.im.crop(a.im.getbbox())
    a.w, a.h = a.im.size[0] // K, a.im.size[1] // K
    a.save(name)


def thing(name, item, c, acc):
    a = Cut(420, 720)
    if item == 'bottle': draw_bottle(a, 210, 700, 2.7, c, acc)
    else: draw_cup(a, 210, 700, 3.4, c, acc)
    a.im = a.im.crop(a.im.getbbox())
    a.w, a.h = a.im.size[0] // K, a.im.size[1] // K
    a.save(name)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    truck()
    leaves()
    leaves('farm', ('FFF3DC', 'F5D7A1'), '6B7A2A', 'E08A1E')
    bars()
    bottle()
    phone()
    people()
    ship()
    people('cafe', ('F4E6EE', 'DDB7CB'), ('8A1C5A', '3C0D28', 'F5A524'))
    portrait('p_student', ('F1DCE7', 'D9A9C2'), '8A1C5A')
    portrait('p_girl', ('3A0B2A', 'E6007E'), 'C6F432', 'F0C4A0', '1B1418', True)
    portrait('p_user', ('D8F0E2', '9FD6B8'), '0E7C4A', 'E2AC82', '2A211E', True)
    portrait('p_worker', ('FBE7DA', 'F0BE9C'), '2E6F73', 'C98F66')
    screen('s_video', 'B0125F', 'C6F432', 'video')
    screen('s_app', 'E6007E', 'C6F432', 'app')
    screen('s_film', '8A1C5A', 'F5A524', 'video')
    screen('s_seat', '8A1C5A', 'F5A524', 'app')
    screen('s_green', '0E7C4A', 'FFD23F', 'app')
    hero('c_girl', '6D3BFF', 'C6F432', 'bottle', phones=True)
    hero('c_boy', 'E6007E', 'C6F432', 'bottle', 'C98F66', '2A211E', False)
    hero('c_cafe', '8A1C3A', 'F5A524', 'cup', 'E8B48C', '2A211E')
    hero('c_student', '3C5A78', 'F5A524', 'cup', 'E2AC82', '2A211E', False)
    b = Cut(900, 1000)
    person(b, 450, 1000, 1.75, '2E6F73', 'C98F66')
    b.p([(370, 590), (450, 690), (530, 590), (495, 580), (450, 640), (405, 580)], 'FFD23F')
    b.r(188, 895, 524, 46, 'FFD23F')
    b.im = b.im.crop(b.im.getbbox())
    b.w, b.h = b.im.size[0] // K, b.im.size[1] // K
    b.save('c_worker')
    hero('c_app', 'FFFFFF', 'FFB347', 'phone', 'E2AC82', '2A211E')
    thing('c_bottle', 'bottle', 'E6007E', 'C6F432')
    thing('c_cup', 'cup', '8A1C3A', 'F5A524')
    print(len(os.listdir(OUT)), 'tranh ở', OUT)
