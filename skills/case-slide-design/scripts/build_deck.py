#!/usr/bin/env python3
"""build_deck.py: dựng slide giải case (.pptx, mọi thứ sửa được trong PowerPoint) từ file nội dung JSON.

    python build_deck.py deck.json deck.pptx

Cấu trúc deck.json: references/spec.md. Chữ trong JSON dùng được **đậm** và ==nhấn==.
Chữ dài quá chỗ chứa sẽ được báo ra màn hình để cắt bớt hoặc tách slide, không tự thu nhỏ dưới cỡ tối thiểu.
"""
import argparse
import json
import math
import os
import re
import sys

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_TICK_LABEL_POSITION
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from case_layouts import NEED, CaseLayouts, compact  # noqa: E402

W, H, M = 13.333, 7.5, 0.55
MIN_BODY = 11  # cỡ chữ nhỏ nhất cho phép ở phần nội dung


# ---------------------------------------------------------------- màu
def rgb(c):
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return ''.join(f'{round(x + (y - x) * t):02X}' for x, y in zip(rgb(a), rgb(b)))


def lum(c):
    v = [x / 255 for x in rgb(c)]
    v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def contrast(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + .05) / (y + .05)


def readable(c, bg, target=4.5):
    """Đẩy màu c đậm hoặc nhạt dần tới khi đọc được trên nền bg."""
    to = '000000' if lum(bg) > .18 else 'FFFFFF'
    for i in range(21):
        k = mix(c, to, i / 20)
        if contrast(k, bg) >= target:
            return k
    return to


STYLES = {
    # tabs: thanh tab trên cùng; editorial: tiêu đề hai cỡ + câu dẫn; neon: nền đen, khối màu; header: dải tiêu đề gradient
    'tabs': dict(bg='FFFFFF', ink='1E1E24', head='Montserrat', body='Montserrat', script='Montserrat', radius=.06),
    'editorial': dict(bg='FFF9F3', ink='1F1A1C', head='Montserrat', body='Montserrat', script='Montserrat', radius=.12),
    'neon': dict(bg='060608', ink='FFFFFF', head='Montserrat', body='Montserrat', script='Montserrat', radius=.05),
    # consulting: trắng, xanh đậm, tiêu đề câu dài căn trái (case chiến lược, tài chính, vận hành); earth: nền kem, xanh lá, cam (ESG, xã hội)
    'consulting': dict(bg='FFFFFF', ink='1B2333', head='Montserrat', body='Montserrat', script='Montserrat', radius=0),
    'earth': dict(bg='F7F4E9', ink='23302A', head='Montserrat', body='Montserrat', script='Montserrat', radius=.1),
    # brand: cả slide phủ màu thương hiệu, nhãn và số lớn màu nhấn (vàng)
    'brand': dict(bg='0B7A3B', ink='FFFFFF', head='Montserrat', body='Montserrat', script='Montserrat', radius=.1),
    'header': dict(bg='F6FBFE', ink='17233A', head='Montserrat', body='Montserrat', script='Montserrat', radius=.03),
}


# Bộ font: (tiêu đề, nội dung, chữ nhấn). Đều có đủ dấu tiếng Việt. Chữ nhấn luôn in đậm nghiêng.
FONTS = {
    'montserrat': ('Montserrat', 'Montserrat', 'Montserrat'),          # mặc định
    'be-vietnam': ('Be Vietnam Pro', 'Be Vietnam Pro', 'Be Vietnam Pro'),
    'lexend': ('Lexend', 'Be Vietnam Pro', 'Lexend'),
    'playfair': ('Playfair Display', 'Montserrat', 'Playfair Display'),
    'anton': ('Anton', 'Montserrat', 'Montserrat'),
    'segoe': ('Segoe UI', 'Segoe UI', 'Segoe UI'),                     # có sẵn trên Windows, không cần cài
    'arial': ('Arial', 'Arial', 'Arial'),                              # có sẵn trên mọi máy
}


def make_theme(spec):
    name = spec.get('style', 'tabs')
    if name not in STYLES:
        sys.exit(f'style "{name}" không có. Chọn: {", ".join(STYLES)}')
    t = dict(STYLES[name], style=name)
    p = spec.get('brand', 'C2186B').lstrip('#').upper()
    t['primary'] = p
    t['accent'] = spec.get('accent', {'neon': 'FF6A00', 'brand': 'FFE94A', 'earth': 'E4572E'}.get(name, 'F59E0B')).lstrip('#').upper()
    if name == 'brand':   # nền là màu thương hiệu, đủ tối để chữ trắng đọc được; màu nhấn lên vai chính
        t['bg'] = readable(p, 'FFFFFF', 5.5)
        t['primary'] = p = t['accent']
    fo = spec.get('fonts', 'montserrat')
    if isinstance(fo, str):
        if fo in FONTS: t['head'], t['body'], t['script'] = FONTS[fo]
        else: t['head'] = t['body'] = t['script'] = fo   # tên font bất kỳ
    else:
        t['head'] = fo.get('head', 'Montserrat')
        t['body'] = fo.get('body', t['head'])
        t['script'] = fo.get('accent', t['head'])
    for k in ('bg', 'ink', 'head', 'body', 'script'):
        if spec.get(k):
            t[k] = spec[k].lstrip('#') if k in ('bg', 'ink') else spec[k]
    t['isdark'] = lum(t['bg']) < .18
    t['deep'] = mix(t['bg'], '000000', .45) if name == 'brand' else mix(p, '000000', .55)
    if t['isdark']:
        t.update(tint=mix(t['bg'], p, .22), tint2=mix(t['bg'], 'FFFFFF', .10), line=mix(t['bg'], 'FFFFFF', .32), muted='B9BAC4')
    else:
        t.update(tint=mix('FFFFFF', p, .10), tint2=mix('FFFFFF', p, .20), line=mix('FFFFFF', p, .38), muted='5D6170')
    t['pool'] = [x.lstrip('#').upper() for x in spec.get('palette', [])] or (
        [p, '15803D', '6D3BFF', t['accent']] if name == 'neon' else [p, 'FFFFFF', mix(p, t['bg'], .35), mix('FFFFFF', t['bg'], .25)] if name == 'brand' else [t['deep'], p, mix(p, 'FFFFFF', .25), t['accent']])
    return t


# ---------------------------------------------------------------- chữ
MARK = re.compile(r'(\*\*.+?\*\*|==.+?==)')


def plain(s):
    return str(s).replace('**', '').replace('==', '')


HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, 'font_widths.json'), encoding='utf-8') as _f:
    WIDTHS = json.load(_f)   # bề rộng ký tự thật của font, đơn vị 1/1000 em
NB = '\u00a0'
with open(os.path.join(HERE, 'compounds.txt'), encoding='utf-8') as _f:
    COMPOUNDS = sorted({c.strip() for ln in _f if not ln.startswith('#') for c in ln.split(',') if c.strip()}, key=len, reverse=True)
COMPOUND_RX = re.compile(r'(?<!\w)(?:%s)(?!\w)' % '|'.join(map(re.escape, COMPOUNDS)), re.I)
# nên xuống dòng trước các từ này
JOINTS = set('và hoặc nhưng để cho vào trong trên tại từ với mà nên vì khi nếu của mỗi là theo bằng qua tới đến như không chưa được có'.split())
STICK = [(re.compile(r'(\d[\d.,–%]*(?:\*\*|==)?) (?=(?:\*\*|==)?[^\W\d])'), r'\1' + NB),        # số đi liền danh từ phía sau
         (re.compile(r'\b([Tt]háng|[Nn]ăm|[Tt]uần|[Gg]iai đoạn|[Pp]hase|[Vv]òng|[Qq]uý|[Tt]op) (?=\d)'), r'\1' + NB),
         (re.compile(r'(?<=[.!?:;] )(\w+) (?=\w)'), r'\1' + NB),   # chữ đầu câu mới không đứng lẻ cuối dòng
         (re.compile(r'(?<=\w)~(?=\w)'), NB), (re.compile(r' (?=[=<>≥≤+&→–-] )|(?<= [=<>≥≤+&→]) '), NB)]


def cw(ch, bold, font='Montserrat'):
    """Bề rộng ký tự theo em. Font lạ thì dùng số của Montserrat (font rộng) nên vẫn vừa."""
    if ch == '\u2060': return 0
    t = WIDTHS.get(font) or WIDTHS['Montserrat']
    if bold and font + '|b' in WIDTHS: t = WIDTHS[font + '|b']
    elif bold and font not in WIDTHS: t = WIDTHS['Montserrat|b']
    return t.get(ch, 620) / 1000


def loosen(para, size, w, bold, font):
    """Cụm bị dính mà rộng hơn cả dòng thì tách lại, nếu không PowerPoint sẽ cắt giữa một chữ."""
    wide = lambda t: sum(cw(c, True if bold else '**' in t or '==' in t, font) for c in plain(t)) * size / 72 * 1.06 > w
    return ' '.join(t.replace(NB, ' ') if NB in t and wide(t) else t for t in para.split(' '))


def wrap(para, size, w, bold=False, font='Montserrat'):
    """Ngắt dòng giống PowerPoint. Trả về danh sách dòng, mỗi dòng là (số từ, bề rộng)."""
    k, lines, cur, cnt, on = size / 72 * (1.02), [], 0, 0, bold
    sp = cw(' ', bold, font) * k
    for word in loosen(para, size, w, bold, font).split(' '):
        ww, on = 0, on
        for part in re.split(r'(\*\*|==)', word):
            if part in ('**', '=='): on = not on
            else: ww += sum(cw(c, bold or on, font) for c in part) * k
        if cnt and cur + sp + ww > w:
            lines.append((cnt, cur))
            cur, cnt = ww, 1
        else: cur, cnt = cur + (sp if cnt else 0) + ww, cnt + 1
        while cur > w > 0 and cnt == 1:
            lines.append((1, w))
            cur -= w
    return lines + [(cnt, cur)]


def paras(txt, size, w):
    """Từng đoạn và bề rộng thật của nó (gạch đầu dòng bị thụt lề)."""
    for para in str(txt).split('\n'):
        yield (para[2:], w - size * .95 / 72, True) if para.startswith('• ') else (para, w, False)


def nlines(txt, size, w, bold=False, font='Montserrat'):
    return sum(len(wrap(p, size, pw, bold, font)) + (.2 if b else 0) for p, pw, b in paras(stick(txt), size, w))


def orphan(lines, w):
    """Dòng cuối bị rớt lẻ: một từ, hoặc hai từ ngắn."""
    return len(lines) > 1 and (lines[-1][0] == 1 or (lines[-1][0] == 2 and lines[-1][1] < .3 * w))


def stick(txt):
    txt = COMPOUND_RX.sub(lambda m: m.group().replace(' ', NB), str(txt))
    for rx, to in STICK: txt = rx.sub(to, txt)
    return re.sub(r'(?<=\w)–(?=\w)', '\u2060–\u2060', txt)


def tidy(para, size, w, bold, font):
    """Dòng cuối lẻ chữ thì dính cụm từ cuối lại để cả cụm cùng xuống dòng, đọc vẫn có nghĩa."""
    para = loosen(para, size, w, bold, font)
    lines = wrap(para, size, w, bold, font)
    if not orphan(lines, w): return para
    words, best = para.split(' '), (-2.5, para)
    for n in range(1, min(6, len(words))):
        new = ' '.join(words[:-n] + [NB.join(words[-n:])])
        got = wrap(new, size, w, bold, font)
        if len(got) > len(lines) or got[-1][1] > .93 * w: continue
        a, b = plain(words[-n - 1]), plain(words[-n]).split(NB)[0].lower()
        size_ok = 2 if got[-1][1] >= .3 * w else 0
        score = size_ok + (2 if a[-1:] in ',.;:' else 0) + (1.5 if b in JOINTS else 0) - (2 if a.lower() in JOINTS else 0) - abs(got[-1][1] / w - .5)
        if min(g[1] for g in got[:-1] or got) < .45 * w: score -= 4   # đừng đẩy chữ lẻ sang dòng giữa
        if score > best[0]: best = (score, new)
    return loosen(best[1], size, w, bold, font)


def guard(para, size, w, bold, font):
    """PowerPoint vẫn ngắt sau dấu – trong khoảng số (14–17h). Cụm đó đứng đầu dòng thì xuống dòng hẳn trước nó."""
    if '\u2060' not in para: return para
    words, at, out = para.split(' '), 0, ''
    starts = set()
    for cnt, _ in wrap(para, size, w, bold, font):
        starts.add(at)
        at += cnt
    for i, t in enumerate(words): out += ('' if i == 0 else '\v' if i in starts and '\u2060' in t else ' ') + t
    return out.replace('\u2060', '')


def as_text(v):
    """list -> gạch đầu dòng."""
    return '\n'.join('• ' + str(i) for i in v) if isinstance(v, (list, tuple)) else str(v or '')


class Big(float):
    """Cỡ chữ của số lớn và câu lớn: không bị trần cỡ chữ của khối trong grid."""


class Deck(CaseLayouts):
    mix, readable, Big = staticmethod(mix), staticmethod(readable), Big

    @staticmethod
    def rgbc(c): return RGBColor(*rgb(c))

    def __init__(self, spec, base):
        self.spec, self.base, self.t = spec, base, make_theme(spec)
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Inches(W), Inches(H)
        self.warn, self.hints, self.no, self.s = [], [], 0, None
        self.sections = spec.get('sections') or list(dict.fromkeys(x['section'] for x in spec['slides'] if x.get('section')))
        self.dark, self.bgc = self.t['isdark'], self.t['bg']
        pos = spec.get('nav', 'bottom' if self.t['style'] in ('neon', 'consulting', 'earth') else 'top')
        self.foot = pos == 'bottom' and bool(self.sections)   # thanh phần ở mép trên hay mép dưới
        self.heading = spec.get('heading_style', {'consulting': 'plain', 'earth': 'chip', 'neon': 'chip', 'brand': 'chip', 'editorial': 'chip'}.get(self.t['style'], 'bar'))
        self.region = None            # đang vẽ trong một ô của slide ghép (layout grid) thì là (x, y, w, h)
        self.kh = self.kv = 1.0       # tỉ lệ thu nhỏ nhãn và khoảng cách theo kích thước ô
        self.lo, self.cap = MIN_BODY, 99

    def hint(self, msg):
        if f'slide {self.no}: {msg}' not in self.hints: self.hints.append(f'slide {self.no}: {msg}')

    def note(self, msg):
        self.warn.append(f'slide {self.no}: {msg}')

    # màu phụ thuộc slide sáng hay tối
    @property
    def ink(self): return 'FFFFFF' if self.dark else self.t['ink']

    @property
    def muted(self): return 'D5D5DC' if self.dark else self.t['muted']

    @property
    def surface(self):
        if self.t['isdark']: return self.t['tint2']
        return mix(self.t['deep'], 'FFFFFF', .10) if self.dark else self.t['tint']

    @property
    def em(self):
        # trên nền tối, màu thương hiệu trầm sẽ bị đục khi làm nhạt, nên dùng màu nhấn
        p = self.t['primary'] if not self.dark or contrast(self.t['primary'], self.bgc) >= 4.5 else self.t['accent']
        return readable(p, self.bgc)

    def on(self, fill):
        return 'FFFFFF' if contrast('FFFFFF', fill) >= min(3.6, contrast('1A1A1A', fill)) else '1A1A1A'

    @property
    def lift(self):
        """Nền cho cột, hàng hoặc khối cần nổi lên."""
        if self.t['style'] == 'brand': return mix(self.bgc, '000000', .4)
        return mix(self.bgc, self.t['primary'], .38) if self.dark else self.t['tint2']

    def hot(self, fill, need=4.5):
        """Màu nhấn trên khối đậm; không đủ tương phản thì trả về màu chữ thường của khối."""
        return self.t['accent'] if contrast(self.t['accent'], fill) >= need else self.on(fill)

    def fit(self, txt, w, h, hi, lo=MIN_BODY, bold=False, font=None, sp=1.2):
        font = font or self.t['body']
        if self.region:
            lo = min(lo, self.lo)
            if not isinstance(hi, Big): hi = max(lo, min(hi, self.cap))
        need = lambda z: nlines(txt, z, w, bold, font) * z * sp / 72
        sz = float(hi)
        while sz > lo and need(sz) > h: sz -= .5
        if need(sz) > h * 1.06:
            self.note(f'chữ dài quá chỗ chứa (cần {need(sz):.1f}", có {h:.1f}"): "{plain(txt)[:45]}…"')
        # rớt chữ lẻ ở dòng cuối: thử nhỏ hơn tối đa 1.5pt để kéo chữ đó lên
        lone = lambda z: sum(orphan(wrap(p, z, pw, bold, font), pw) for p, pw, _ in paras(stick(txt), z, w))
        if lone(sz):
            for z in (sz - .5, sz - 1, sz - 1.5):
                if z >= lo and lone(z) < lone(sz) and nlines(txt, z, w, bold, font) < nlines(txt, sz, w, bold, font): return z
        return sz

    def same(self, items, w, h, hi, lo=MIN_BODY, bold=False, font=None):
        """Một cỡ chữ chung cho các ô cùng cấp."""
        return min([self.fit(as_text(i), w, h, hi, lo, bold, font) for i in items if i] or [hi])

    # ------------------------------------------------------------ hình và chữ cơ bản
    def box(self, x, y, w, h, fill=None, line=None, lw=1, grad=None, angle=0, shape=None, radius=None, dash=False, alpha=None, name=None):
        r = self.t['radius'] if radius is None else radius
        kind = shape or (MSO_SHAPE.ROUNDED_RECTANGLE if r else MSO_SHAPE.RECTANGLE)
        sp = self.s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
        if kind == MSO_SHAPE.ROUNDED_RECTANGLE:
            sp.adjustments[0] = min(.5, r / max(min(w, h), .01))
        if grad:
            sp.fill.gradient()
            sp.fill.gradient_angle = angle
            for st, c in zip(sp.fill.gradient_stops, grad):
                st.color.rgb = RGBColor(*rgb(c))
        elif fill:
            sp.fill.solid()
            sp.fill.fore_color.rgb = RGBColor(*rgb(fill))
            if alpha is not None:
                clr = sp._element.spPr.find(qn('a:solidFill'))[0]
                etree.SubElement(clr, qn('a:alpha')).set('val', str(int(alpha * 1000)))
        else:
            sp.fill.background()
        if line:
            sp.line.color.rgb = RGBColor(*rgb(line))
            sp.line.width = Pt(lw)
            if dash: sp.line.dash_style = MSO_LINE.DASH
        else:
            sp.line.fill.background()
        st = sp._element.find(qn('p:style'))   # bỏ bóng đổ và màu mặc định của Office
        if st is not None: sp._element.remove(st)
        if name: sp.name = name
        return sp

    def text(self, x, y, w, h, txt, size=14, lo=MIN_BODY, bold=False, italic=False, color=None, align='l', anchor='t', font=None,
             into=None, tf=None, pad=0, accent=None, sp=1.08, fixed=None, name=None, script=False, room=0):
        txt = as_text(txt)
        if not txt: return None
        font = font or self.t['body']
        pad0 = pad
        if into is not None and into._element.spPr.find(qn('a:prstGeom')).get('prst') == 'roundRect':
            pad += .293 * into.adjustments[0] * min(w, h)   # hình bo góc tự chừa thêm lề cho chữ
        vp = min(pad, .08) if h > .5 else .01   # nhãn một dòng: không tốn chỗ cho lề trên dưới
        sz = fixed or self.fit(txt, w - 2 * pad, h - 2 * vp, size, min(lo, size), bold, font)
        if tf is None:
            tb = into or self.s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
            if name: tb.name = name
            tf = tb.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_right = Inches(pad0)
            tf.margin_top = tf.margin_bottom = Inches(vp)
            tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[anchor]
        color = color or self.ink
        txt = stick(txt)
        if h < 8:   # (ô bảng truyền h = 9: không giãn) còn chỗ thì giãn dòng cho đầy ô thay vì để trống
            need, have = nlines(txt, sz, w - 2 * pad, bold, font) * sz * 1.2 / 72, h - 2 * vp
            room = max(0, 1 - need / max(have, .01))
            if room > .25 and nlines(txt, sz, w - 2 * pad, bold, font) >= 2 and sp > 1.02 and sz < 18: sp = min(1.3, sp + room * .3)
            if self.region and have > .75 and room > .62 and len(txt) > 25 and '[ẢNH]' not in txt and not isinstance(size, Big): self.hint(f'ô còn trống nhiều: "{plain(txt)[:40]}"')
        for i, para in enumerate(txt.split('\n')):
            p = tf.paragraphs[0] if i == 0 and not tf.paragraphs[0].runs else tf.add_paragraph()
            p.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}[align]
            p.line_spacing = sp
            if para.startswith('• '):   # gạch đầu dòng thật, thụt lề treo
                para = para[2:]
                p.alignment = PP_ALIGN.LEFT
                p.space_after = Pt(sz * (.22 + min(.5, room * .8)))
                pPr = p._p.get_or_add_pPr()
                ind = int(sz * 12700 * .95)
                pPr.set('marL', str(ind))
                pPr.set('indent', str(-ind))
                etree.SubElement(pPr, qn('a:buChar')).set('char', '•')
            pw = w - 2 * pad - (sz * .95 / 72 if p.space_after else 0)
            para = guard(tidy(para, sz, pw, bold, font), sz, pw, bold, font)
            for part in MARK.split(para):
                if not part: continue
                hot = part.startswith('==')
                use = self.t['script'] if hot and script else font
                for k, piece in enumerate(plain(part).split('\v')):
                    if k: p.add_line_break()
                    if not piece: continue
                    r = p.add_run()
                    r.text = piece
                    f = r.font
                    f.size, f.name, f.italic = Pt(sz), use, bool(italic or (hot and script))
                    f.bold = use != 'Anton' and bool(bold or part.startswith('**') or hot)   # Anton vốn đã đậm
                    f.color.rgb = RGBColor(*rgb((accent or color) if hot else color))
        return sz

    def card(self, x, y, w, h, txt, fill=None, line=None, grad=None, angle=0, pad=.14, shape=None, radius=None, dash=False, lw=1, color=None, **kw):
        sp = self.box(x, y, w, h, fill, line, lw, grad, angle, shape, radius, dash)
        base = grad[0] if grad else fill
        self.text(x, y, w, h, txt, color=color or (self.on(base) if base else None), pad=pad, into=sp, **kw)
        return sp

    def stack(self, x, y, w, h, parts, fill=None, line=None, lw=1, pad=.16, align='l', radius=None):
        """Nhãn + nội dung trong CÙNG một hộp, căn giữa theo chiều dọc, khoảng cách giữa các phần đều nhau.
        parts: [dict(txt, size, bold, color, font, accent)], cỡ chữ đã tính sẵn."""
        sp, body = self.box(x, y, w, h, fill, line, lw, radius=radius), self.t['body']
        parts, iw = [p for p in parts if p and p.get('txt')], w - 2 * pad - .59 * (self.t['radius'] if radius is None else radius)
        tf = sp.text_frame
        tf.word_wrap, tf.vertical_anchor = True, MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = Inches(pad)
        tf.margin_top = tf.margin_bottom = Inches(.04)
        need = sum(nlines(as_text(p['txt']), p['size'], iw, p.get('bold', False), p.get('font', body)) * p['size'] * 1.2 / 72 for p in parts)
        left = max(0, h - .08 - need)
        gap = min(.16, max(.02, left / (len(parts) + 1)))
        for p in parts:
            kw = {k: v for k, v in p.items() if k not in ('txt', 'size')}
            self.text(0, 0, iw, 9, p['txt'], fixed=p['size'], tf=tf, align=align, room=min(.5, left / max(h, .01)) * .7, **kw)
            if p is not parts[-1]: tf.paragraphs[-1].space_after = Pt(gap * 72)
        if self.region and h > .9 and need < .25 * h: self.hint(f'ô còn trống nhiều: "{plain(as_text(parts[-1]["txt"]))[:40]}"')
        return sp

    def line(self, x1, y1, x2, y2, color=None, lw=1.25, arrow=False, dots=False):
        c = self.s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        c.line.color.rgb = RGBColor(*rgb(color or self.em))
        c.line.width = Pt(lw)
        ln = c.line._get_or_add_ln()
        st = c._element.find(qn('p:style'))   # bỏ bóng đổ mặc định
        if st is not None: c._element.remove(st)
        if dots: etree.SubElement(ln, qn('a:headEnd')).set('type', 'oval')
        if arrow or dots: etree.SubElement(ln, qn('a:tailEnd')).set('type', 'triangle' if arrow else 'oval')
        return c

    def picture(self, x, y, w, h, path, label='ảnh minh họa', frame=None, rounded=True, cutout=False):
        """Ảnh cắt vừa khung. Chưa có ảnh thì để ô giữ chỗ và cảnh báo. frame: phone | browser | None"""
        if frame == 'phone':
            self.box(x, y, w, h, '15151A', '4A4A55', 1.5, radius=min(w, h) * .12)
            b = w * .05
            x, y, w, h = x + b, y + b * 1.6, w - 2 * b, h - 3.2 * b
        elif frame == 'browser':
            self.box(x, y, w, h, '2A2A33', radius=.08)
            for i, c in enumerate(('FF5F57', 'FEBC2E', '28C840')):
                self.box(x + .12 + i * .16, y + .09, .09, .09, c, shape=MSO_SHAPE.OVAL)
            x, y, w, h = x + .05, y + .27, w - .1, h - .32
        full = os.path.join(self.base, path) if path else None
        if full and os.path.exists(full):
            with Image.open(full) as im: iw, ih = im.size
            if cutout:   # PNG tách nền: giữ nguyên tỉ lệ, đứng sát đáy khung
                k = min(w / iw, h / ih)
                return self.s.shapes.add_picture(full, Inches(x + (w - iw * k) / 2), Inches(y + h - ih * k), Inches(iw * k), Inches(ih * k))
            pic = self.s.shapes.add_picture(full, Inches(x), Inches(y), Inches(w), Inches(h))
            a, b = iw / ih, w / h
            if a > b: pic.crop_left = pic.crop_right = (1 - b / a) / 2
            else: pic.crop_top = pic.crop_bottom = (1 - a / b) / 2
            if rounded and not frame:
                pic.auto_shape_type = MSO_SHAPE.ROUNDED_RECTANGLE
                av = pic._element.spPr.find(qn('a:prstGeom')).find(qn('a:avLst'))
                gd = etree.SubElement(av, qn('a:gd'))
                gd.set('name', 'adj')
                gd.set('fmla', f'val {int(100000 * min(.5, .1 / min(w, h)))}')
            return pic
        self.note(f'chưa có ảnh: {label}' + (f' ({path} không tồn tại)' if path else ''))
        f = self.surface
        self.card(x, y, w, h, f'[ẢNH] {label}', f, self.t['line'], dash=True, align='c', anchor='m', size=12, lo=9, color=readable(self.t['muted'], f))

    def bg(self, color=None, grad=None):
        self.bgc = color or mix(grad[0], grad[1], .5)
        fill = self.s.background.fill
        if grad:
            fill.gradient()
            fill.gradient_angle = 315
            for st, c in zip(fill.gradient_stops, grad): st.color.rgb = RGBColor(*rgb(c))
        else:
            fill.solid()
            fill.fore_color.rgb = RGBColor(*rgb(color))

    # ------------------------------------------------------------ khung slide: nền, điều hướng, tiêu đề, kết luận, nguồn
    def glow(self):
        """Quầng màu mờ ở góc cho các kiểu marketing, để nền không phẳng."""
        t, st = self.t, self.t['style']
        if st not in ('neon', 'editorial', 'brand') or self.spec.get('glow') is False: return
        spots = {'neon': [(W - 3.2, -2.6, 5.5, t['pool'][2 % len(t['pool'])], 45), (-2.6, H - 3.2, 5.2, t['primary'], 38)],
                 'brand': [(W - 3.6, -2.8, 6, mix(t['bg'], 'FFFFFF', .35), 45), (-2.6, H - 3.4, 5.6, '000000', 30)]}.get(st) or (
                 [(W - 3.4, -2.8, 5.6, t['primary'], 55), (-2.4, H - 3.2, 5, t['accent'], 22)] if self.dark else [(W - 3, -2.8, 5, mix('FFFFFF', t['primary'], .5), 40), (-2.6, H - 3, 4.8, mix('FFFFFF', t['accent'], .6), 35)])
        for x, y, r, c, a in spots:
            sp = self.box(x, y, r, r, c, shape=MSO_SHAPE.OVAL, alpha=a, name='decor')
            ef = etree.SubElement(sp._element.spPr, qn('a:effectLst'))
            etree.SubElement(ef, qn('a:softEdge')).set('rad', str(int(1.5 * 914400)))

    def nav(self, cur):
        t, n = self.t, len(self.sections)
        if not n or self.spec.get('nav') is False: return 0
        w, nh, st = W / n, .42 if not self.foot else .34, t['style']
        y = 0 if not self.foot else H - nh
        off, on_ = {'neon': ('1D1D22', t['primary']), 'brand': (mix(t['bg'], '000000', .35), t['primary']), 'editorial': (t['tint2'], t['primary']), 'earth': (t['tint2'], t['primary'])}.get(st, (t['tint2'], t['deep']))
        edge = t['bg'] if t['isdark'] else t['deep'] if st != 'earth' else t['bg']
        fs = self.same([s.upper() for s in self.sections], w - .12, .25, 12 if not self.foot else 10.5, 8, True)
        for i, sec in enumerate(self.sections):
            self.card(i * w, y, w, nh, sec.upper(), on_ if sec == cur else off, edge, radius=0, fixed=fs, bold=True, align='c', anchor='m', pad=.06, lw=.75)
        return nh if not self.foot else 0

    def frame(self, d, dark=False):
        """Vẽ khung chung, trả về vùng nội dung (x, y, w, h)."""
        if self.region:
            _, _, w, h = self.region
            self.kh, self.kv = max(.42, min(1, w / 12.2)), max(.5, min(1, h / 5.2))
            return self.region
        t, st = self.t, self.t['style']
        M = .35 if d.get('layout') == 'grid' else globals()['M']
        self.dark = bool(t['isdark'] or dark)
        if dark and not t['isdark']: self.bg(grad=(mix(t['deep'], '000000', .55), t['deep']))
        else: self.bg(t['bg'])
        self.glow()
        top = self.nav(d.get('section'))
        title, kick = d.get('title', ''), d.get('kicker', '')
        if st in ('consulting', 'earth'):   # câu kết luận dài, căn trái, tối đa hai dòng
            y = .2
            if kick:
                self.text(M, y, W - 2 * M, .26, kick.upper(), 11, 9, bold=True, color=self.readable(t['accent'], self.bgc))
                y += .28
            if st == 'earth': self.box(W - .95, -.85, 1.75, 1.75, mix(self.bgc, t['primary'], .16), shape=MSO_SHAPE.OVAL, name='decor')
            self.text(M, y, W - 2 * M - (.9 if st == 'earth' else 0), .72, title, 21, 15, bold=True, font=t['head'], anchor='m', accent=self.readable(t['accent'], self.bgc) if st == 'earth' else self.em,
                      color=None if self.dark else t['deep'], name='Title')
            y += .84
            if st == 'consulting':
                self.line(M, y, W - M, y, self.em, 2)
                y += .14
        elif st == 'header':
            self.box(0, top, W, .66, grad=(t['deep'], t['primary']), radius=0)
            self.text(M, top + .04, W - 2 * M, .58, title, 20, 14, bold=True, font=t['head'], color='FFFFFF', anchor='m', name='Title')
            y = top + .8
            if kick:
                self.text(M, top + .71, W - 2 * M, .3, kick, 14, 11, bold=True, color=self.em)
                y = top + 1.06
        elif st == 'editorial':
            m = COMPOUND_RX.match(kick)
            if kick:   # tiêu đề hai cỡ: từ đầu nhỏ, từ sau lớn và lệch phải, nối bằng đường mảnh tới câu kết luận
                a, _, b = kick.partition(' ') if not m else (m.group(), '', kick[m.end():].strip())
                if not b: a, b = '', a
                if a: self.text(M, top + .08, 2.6, .32, a, 15, 12, bold=True, font=t['head'])
                self.text(M + (.22 if a else 0), top + .34, 3.4, .5, b, 23, 14, bold=True, font=t['head'], color=self.em)
                self.line(M + 3.6, top + .5, M + 4.2, top + .5, dots=True)
                self.text(M + 4.35, top + .1, W - 2 * M - 4.35, .8, title, 18, 13, bold=True, font=t['head'], anchor='m', accent=self.em, name='Title')
            else:
                self.text(M, top + .1, W - 2 * M, .8, title, 22, 15, bold=True, font=t['head'], anchor='m', accent=self.em, name='Title')
            y = top + 1.0
        elif st == 'brand':   # nhãn màu nhấn bên trái + câu kết luận bên phải
            o = 0
            if kick:
                o = 2.35
                self.card(M, top + .22, 2.1, .56, kick, t['primary'], size=14, lo=10, bold=True, align='c', anchor='m', pad=.08, radius=.28)
            self.text(M + o, top + .12, W - 2 * M - o, .78, title, 20, 14, bold=True, font=t['head'], anchor='m', accent=self.em, name='Title')
            y = top + 1.05
        elif st == 'neon':
            up = title if t['head'] != 'Anton' else ''.join(p if p.startswith('==') else p.upper() for p in MARK.split(title))
            self.text(M, top + .1, W - 2 * M, .8, up, 24, 15, bold=True, font=t['head'], anchor='m', accent=self.em, script=True, name='Title')
            y = top + 1.0
        else:
            y = top + .14
            if kick:
                self.text(M, y, W - 2 * M, .28, kick.upper(), 12, 10, bold=True, color=self.em, align='c')
                y += .28
            self.text(M, y, W - 2 * M, .56, title, 20, 14, bold=True, font=t['head'], align='c', anchor='m', accent=self.em, name='Title')
            y += .66
        lift = .36 if self.foot else 0
        bottom = 7.1 - lift
        if d.get('source'): self.text(M, 7.17 - lift, W - 2 * M - .8, .22, 'Nguồn: ' + d['source'], 9, 8, color=self.muted)
        if self.spec.get('page_numbers', True): self.text(W - M - .5, 7.16 - lift, .5, .24, str(self.no), 10, 9, bold=True, color=self.muted, align='r')
        if d.get('takeaway'):
            f = t['primary'] if self.dark else t['deep']
            self.card(M, bottom - .6, W - 2 * M, .58, d['takeaway'], f, size=16, lo=12, bold=True, align='c', anchor='m', accent=self.hot(f))
            bottom -= .76
        return M, y, W - 2 * M, bottom - y

    # ------------------------------------------------------------ khối dùng chung
    def _cards(self, cards, x, y, w, h, gap=.22):
        t, n = self.t, len(cards)
        c = (w - gap * (n - 1)) / n
        hd = .42 if not self.region else .3
        sz = self.same([k.get('text') for k in cards], c - .3, h - hd - .3, 15)
        ts = self.same([k['title'] for k in cards], c - .42, hd - .08, 14, 10, True)
        for i, k in enumerate(cards):
            xx = x + i * (c + gap)
            col = t['pool'][i % len(t['pool'])] if t['style'] == 'neon' else t['primary']
            fill = None if t['isdark'] else mix(self.bgc, 'FFFFFF', .08) if self.dark else 'FFFFFF'
            self.box(xx, y + hd / 2, c, h - hd / 2, fill, col if t['style'] == 'neon' else t['line'], 1.25)
            hc = col if t['style'] == 'neon' or self.dark else t['deep']
            self.card(xx + .12, y, c - .24, hd, k['title'], hc, fixed=ts, bold=True, align='c', anchor='m', pad=.08, radius=.2)
            self.text(xx + .15, y + hd + .1, c - .3, h - hd - .15, k.get('text'), fixed=sz, anchor='m', accent=self.em)

    def _points(self, pts, x, y, w, h, gap=.18):
        if self.region: gap = .08
        ph = (h - gap * (len(pts) - 1)) / len(pts)
        pd, f = .2 if not self.region else .14, self.surface
        pts = [p if isinstance(p, dict) else {'text': p} for p in pts]
        hot = readable(self.t['accent'] if self.t['style'] == 'neon' else self.t['primary'], f)
        ts = 15 if not self.region else 11.5
        tall = ts * 1.2 / 72 + .06 if any(p.get('title') for p in pts) else 0
        sz = self.same([p['text'] for p in pts], w - 2 * pd, ph - tall - .14, 15)
        for i, p in enumerate(pts):
            self.stack(x, y + i * (ph + gap), w, ph, [dict(txt=p.get('title'), size=ts, bold=True, color=hot), dict(txt=p['text'], size=sz, color=self.on(f), accent=hot)], f, pad=pd)

    def _chart(self, c, x, y, w, h):
        t, kind = self.t, c.get('type', 'bar')
        X = XL_CHART_TYPE
        ct = {'bar': X.BAR_CLUSTERED, 'column': X.COLUMN_CLUSTERED, 'stacked': X.COLUMN_STACKED, 'line': X.LINE_MARKERS, 'doughnut': X.DOUGHNUT}.get(kind)
        if ct is None: sys.exit(f'slide {self.no}: chart.type "{kind}" không có. Chọn: bar, column, stacked, line, doughnut')
        cd = CategoryChartData()
        cd.categories = c['categories']
        for s in c['series']: cd.add_series(s.get('name', ''), s['values'])
        if c.get('title'):
            th = .36 if not self.region else .26
            self.text(x, y, w, th, c['title'], 13, 11, bold=True, color=self.muted)
            y, h = y + th, h - th
        ch = self.s.shapes.add_chart(ct, Inches(x), Inches(y), Inches(w), Inches(h), cd).chart
        fs = 12 if not self.region else 10
        ch.font.size, ch.font.name = Pt(fs), t['body']
        ch.font.color.rgb = RGBColor(*rgb(self.ink))
        multi = len(c['series']) > 1
        ch.has_title = False
        ch.has_legend = multi or kind == 'doughnut'
        if ch.has_legend:
            ch.legend.position, ch.legend.include_in_layout = XL_LEGEND_POSITION.BOTTOM, False
        cols = [t['primary'], 'FFFFFF' if t['style'] == 'brand' else t['accent'], mix(t['primary'], self.bgc, .5), self.muted, mix(t['accent'], self.bgc, .5), 'FFFFFF' if self.dark else t['deep']]
        plot = ch.plots[0]
        plot.has_data_labels = True
        dl = plot.data_labels
        dl.show_value = not (kind == 'line' and multi)
        dl.number_format, dl.number_format_is_linked = c.get('format', '#,##0'), False
        dl.font.size, dl.font.bold = Pt(fs), True
        if kind == 'doughnut':
            own = bool(c.get('show_value'))
            dl.show_percentage, dl.show_value = not own, own
            if not own: dl.number_format = '0%'
            for i in range(len(c['categories'])):
                f = plot.series[0].points[i].format.fill
                f.solid()
                f.fore_color.rgb = RGBColor(*rgb(cols[i % len(cols)]))
                lab = plot.series[0].points[i].data_label   # màu nhãn theo từng miếng để luôn đọc được
                lab.font.size, lab.font.bold = Pt(fs), True
                lab.font.color.rgb = RGBColor(*rgb(self.on(cols[i % len(cols)])))
                el = lab._dLbl
                for tag, v in (('c:showVal', own), ('c:showPercent', not own), ('c:showCatName', False), ('c:showSerName', False), ('c:showLegendKey', False)):
                    e = el.find(qn(tag))
                    if e is not None: e.set('val', str(int(v)))
            return
        va, ca = ch.value_axis, ch.category_axis
        va.has_major_gridlines = ca.has_major_gridlines = va.visible = False
        if kind != 'line' and min(v for s in c['series'] for v in s['values']) >= 0: va.minimum_scale = 0
        ca.format.line.color.rgb = RGBColor(*rgb(mix(self.bgc, self.ink, .35)))
        if kind == 'bar': ca.reverse_order = True
        if min(v for s in c['series'] for v in s['values']) < 0: ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW
        if kind != 'line': plot.gap_width = 55
        dl.position = {'line': XL_LABEL_POSITION.ABOVE, 'stacked': XL_LABEL_POSITION.CENTER}.get(kind, XL_LABEL_POSITION.OUTSIDE_END)
        for i, s in enumerate(plot.series):
            col = cols[i % len(cols)]
            if kind == 'line':
                s.format.line.color.rgb = RGBColor(*rgb(col))
                s.format.line.width, s.smooth = Pt(3), False
                s.marker.format.fill.solid()
                s.marker.format.fill.fore_color.rgb = RGBColor(*rgb(col))
                if multi:   # nhiều đường thì chỉ ghi số ở điểm cuối, tránh nhãn đè nhau
                    lab = s.points[len(c['categories']) - 1].data_label
                    lab.font.size, lab.font.bold, lab.position = Pt(13), True, XL_LABEL_POSITION.ABOVE
                    lab.font.color.rgb = RGBColor(*rgb(readable(col, self.bgc)))
                continue
            s.format.fill.solid()
            s.format.fill.fore_color.rgb = RGBColor(*rgb(col))
            if not multi and c.get('posneg'):   # dương xanh, âm đỏ
                s.invert_if_negative = False
                for k, v in enumerate(c['series'][0]['values']):
                    f = s.points[k].format.fill
                    f.solid()
                    f.fore_color.rgb = RGBColor(*rgb('2E9E5B' if v >= 0 else 'D0453B'))
                for pt in s._element.findall(qn('c:dPt')):   # không cho PowerPoint đổi cột âm thành trắng
                    inv = pt.find(qn('c:invertIfNegative'))
                    if inv is None:
                        inv = etree.Element(qn('c:invertIfNegative'))
                        pt.insert(1, inv)
                    inv.set('val', '0')
            elif not multi and c.get('highlight') is not None:   # chỉ tô màu cột cần nhìn, còn lại xám
                hl = c['highlight'] if isinstance(c['highlight'], list) else [c['highlight']]
                for k in range(len(c['categories'])):
                    f = s.points[k].format.fill
                    f.solid()
                    f.fore_color.rgb = RGBColor(*rgb(t['primary'] if k in hl else mix(self.bgc, self.ink, .28)))

    def _table(self, head, rows, x, y, w, h, widths=None, hi=14, hl=None, align=None):
        t, n = self.t, len(head)
        widths = widths or [1] * n
        ws = [w * k / sum(widths) for k in widths]
        rows = [[c['text'] if isinstance(c, dict) and not {'fill', 'font'} & set(c) else c for c in r] for r in rows]
        allr = [head] + rows
        mg = .1 if not self.region else .06
        cell_txt = lambda c: as_text(c['text'] if isinstance(c, dict) else c)

        def heights(sz):
            return [max(nlines(cell_txt(c), sz, ws[j] - 2 * mg - .02, i == 0 or j == 0) for j, c in enumerate(r)) * sz * 1.22 / 72 + (.13 if mg > .08 else .07) for i, r in enumerate(allr)]
        sz = min(hi, self.cap)
        while sz > min(10, self.lo) and sum(heights(sz)) > h: sz -= .5
        cells = [(stick(cell_txt(c)), ws[j] - 2 * mg, i == 0 or j == 0) for i, r_ in enumerate(allr) for j, c in enumerate(r_)]
        lone = lambda z: sum(orphan(wrap(p, z, pw, b, t['body']), pw) for c, cwid, b in cells for p, pw, _ in paras(c, z, cwid))
        sz = min([z for z in (sz, sz - .5, sz - 1) if z >= min(10, self.lo)] or [sz], key=lambda z: (lone(z), -z))
        hs = heights(sz)
        if sum(hs) > h * 1.03: self.note(f'bảng quá dài (cần {sum(hs):.1f}", có {h:.1f}"): bớt dòng hoặc tách slide')
        # lấp đầy chiều cao: kéo các hàng về cao bằng nhau nếu đủ chỗ, không thì chia đều phần dư
        spare, body = h - sum(hs), hs[1:]
        if spare > 0 and body:
            head_h = min(hs[0] + .12, .5 if self.region else .62)
            even = min((h - head_h) / len(body), 1.25)
            if even >= max(body): hs = [head_h] + [even] * len(body)
            else: hs = [k + spare / len(hs) for k in hs]
        tb = self.s.shapes.add_table(len(allr), n, Inches(x), Inches(y), Inches(w), Inches(sum(hs))).table
        tb.horz_banding = tb.first_row = False
        for j, k in enumerate(ws): tb.columns[j].width = Inches(k)
        ln = mix(self.bgc, 'FFFFFF', .45) if self.dark else mix(t['deep'], 'FFFFFF', .25)
        for i, r in enumerate(allr):
            tb.rows[i].height = Inches(hs[i])
            for j, c in enumerate(r):
                cell, special = tb.cell(i, j), isinstance(c, dict) and 'fill' in c
                own = c if isinstance(c, dict) else {}
                if special: f = c['fill']
                elif i == 0: f = t['primary'] if self.dark else t['deep']
                elif hl is not None and j == hl: f = self.lift
                elif j == 0: f = self.surface
                else: f = self.bgc if self.dark else 'FFFFFF'
                if i == 0 and not special:   # tiêu đề chuyển màu từ đậm xuống nhạt
                    cell.fill.gradient()
                    cell.fill.gradient_angle = 270
                    for st, q in zip(cell.fill.gradient_stops, (f, mix(f, t['primary'], .6) if not self.dark else mix(f, '000000', .12))): st.color.rgb = RGBColor(*rgb(q))
                else:
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = RGBColor(*rgb(f))
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                cell.margin_left = cell.margin_right = Inches(mg)
                cell.margin_top = cell.margin_bottom = Inches(mg / 2)
                al = 'c' if i == 0 or j == 0 or special else (align[j] if align else 'l' if len(cell_txt(c)) > 42 else 'c')
                self.text(0, 0, ws[j] - 2 * mg, 9, cell_txt(c), fixed=own.get('size', sz), font=own.get('font'), bold=(i == 0 or j == 0 or special) and 'font' not in own, color=self.on(f) if 'font' not in own else readable(t['primary'], f), align=al, tf=cell.text_frame, accent=readable(t['primary'], f), sp=1.0)
                pr = cell._tc.get_or_add_tcPr()
                for k, tag in enumerate(('a:lnL', 'a:lnR', 'a:lnT', 'a:lnB')):
                    e = etree.Element(qn(tag))
                    e.set('w', '12700')
                    etree.SubElement(etree.SubElement(e, qn('a:solidFill')), qn('a:srgbClr')).set('val', ln)
                    pr.insert(k, e)
        return sum(hs)

    # ------------------------------------------------------------ bố cục
    def l_cover(self, d):
        t, st = self.t, self.t['style']
        self.dark = t['isdark'] or st == 'editorial'
        if st == 'editorial': self.bg(grad=(mix(t['deep'], '000000', .5), mix(t['deep'], t['primary'], .35)))
        else: self.bg(t['bg'])
        if st in ('tabs', 'header', 'consulting', 'earth'):
            self.box(8.6, 0, W - 8.6, H, grad=(t['tint2'], t['tint']), radius=0, name='decor')
            self.box(0, 7.0, W, .5, grad=(t['deep'], t['primary']), radius=0, name='decor')
        elif st == 'brand': self.box(0, 6.9, W, .6, t['primary'], radius=0, name='decor')
        elif st == 'neon':
            for i, c in enumerate(t['pool'][:4]): self.box(0, 1.875 * i, .28, 1.875, c, radius=0, name='decor')
        has = 'image' in d or 'image_label' in d
        w = 7.1 if has else W - 1.9 if st not in ('tabs', 'header', 'consulting', 'earth') else 7.2
        for i, lg in enumerate(d.get('logos', [])): self.picture(.95 + i * .95, .6, .78, .78, lg, 'logo')
        if d.get('kicker'): self.text(.95, 1.6, w, .4, d['kicker'].upper(), 15, 11, bold=True, color=self.em)
        ttl = ''.join(p if p.startswith('==') else p.upper() for p in MARK.split(d['title'])) if t['head'] == 'Anton' else d['title']
        self.text(.95, 2.05, w, 2.35, ttl, 40, 24, bold=True, font=t['head'], anchor='m', accent=self.em, script=st == 'neon', sp=1.0, name='Title')
        if d.get('subtitle'): self.text(.95, 4.5, w, .85, d['subtitle'], 19, 14, color=self.muted)
        if d.get('team'): self.text(.95, 5.45, w, .6, d['team'], 26, 15, bold=True, font=t['script'], italic=True, color=self.em)
        if has: self.picture(8.75 if st == 'neon' or st == 'editorial' else 8.95, .8, 3.95, 5.6, d.get('image'), d.get('image_label', 'ảnh chính của bìa'), d.get('frame'), cutout=d.get('cutout'))

    l_closing = l_cover

    def l_section(self, d):
        t = self.t
        self.dark = True
        self.bg(grad=(mix(t['deep'], '000000', .35), t['bg'] if t['style'] == 'brand' else mix(t['deep'], t['primary'], .4)))
        idx = f"{self.sections.index(d['section']) + 1:02d}" if d.get('section') in self.sections else str(d.get('number', ''))
        self.text(.95, 1.5, 5, 2.1, idx, 120, 60, bold=True, font=t['head'], color=self.em, anchor='b')
        self.text(.95, 3.8, 10.5, 1.3, d['title'], 36, 22, bold=True, font=t['head'], accent=readable(t['accent'], self.bgc), name='Title')
        if d.get('subtitle'): self.text(.95, 5.2, 9.5, .9, d['subtitle'], 18, 14, color='E6E6EC')

    def l_statement(self, d):
        """Nhịp nghỉ: một câu hoặc một con số trên nền tối."""
        t = self.t
        self.dark = True
        if d.get('black') or t['isdark']: self.bg('000000' if d.get('black') else t['bg'])
        else: self.bg(grad=(mix(t['deep'], '000000', .6), mix(t['deep'], t['primary'], .25)))
        if d.get('label'): self.text(1.2, 1.35, W - 2.4, .4, d['label'].upper(), 15, 12, bold=True, color=self.em, align='c')
        self.text(1.2, 1.95, W - 2.4, 2.9, d['title'], 38, 22, bold=True, font=t['head'] if t['style'] != 'neon' else t['body'], align='c', anchor='m', accent=self.em, sp=1.05, name='Title')
        if d.get('subtitle'): self.text(2.2, 5.1, W - 4.4, 1.1, d['subtitle'], 18, 14, align='c', color='E2E2E8')

    def l_rows(self, d):
        """Tóm tắt điều hành: SCQAR, GET-TO-BY... rows: [{label, text}]"""
        x, y, w, h = self.frame(d, d.get('dark'))
        rows, t, g, lw = d['rows'], self.t, .12 * self.kv, max(1.05, 2.6 * self.kh)
        rh = (h - g * (len(rows) - 1)) / len(rows)
        pd = .22 if not self.region else .12
        sz = self.same([r['text'] for r in rows], w - lw - 2 * pd - .04, rh - .14, 15)
        ls = self.same([r['label'] for r in rows], lw - .5 * self.kh, min(.45, rh), 20, 12, True)
        for i, r in enumerate(rows):
            yy, hot, lab = y + i * (rh + g), r.get('hot', i % 2 == 1 and not any('hot' in q for q in rows)), r['label']
            if t['style'] == 'neon':
                c = t['pool'][i % len(t['pool'])]
                self.card(x, yy, lw - .15, rh, lab.upper(), c, font=t['head'], bold=True, fixed=ls, align='c', anchor='m')
                self.card(x + lw, yy, w - lw, rh, r['text'], None, c, lw=1.5, fixed=sz, anchor='m', pad=pd, color=self.ink, accent=readable(c, self.bgc))
                continue
            tb = self.s.shapes.add_textbox(Inches(x), Inches(yy), Inches(lw), Inches(rh))
            self.text(x, yy, lw, rh, lab, into=tb, fixed=ls, bold=True, font=t['head'], color=self.em, anchor='m')
            if len(lab) > 1 and ' ' not in lab:   # chữ cái đầu lớn
                p = tb.text_frame.paragraphs[0]
                p.runs[0].text, p.runs[0].font.size = lab[0], Pt(ls * 1.4)
                r2 = p.add_run()
                r2.text, r2.font.size, r2.font.bold, r2.font.name = lab[1:], Pt(ls), False, t['head']
                r2.font.color.rgb = RGBColor(*rgb(self.em))
            if hot:
                f = t['deep'] if not self.dark else t['primary']
                self.card(x + lw, yy, w - lw, rh, r['text'], f, fixed=sz, anchor='m', pad=pd, accent=readable(t['accent'], f))
            else: self.card(x + lw, yy, w - lw, rh, r['text'], self.surface, fixed=sz, anchor='m', pad=pd, accent=readable(t['primary'], self.surface))

    def l_stats(self, d):
        """Số lớn + diễn giải. stats: [{value, label, note, hot}], cards: [{title, text}] (tùy chọn)"""
        x, y, w, h = self.frame(d, d.get('dark'))
        st, t, reg, cards = d['stats'], self.t, self.region, d.get('cards')
        g, pd = (.1, .1) if reg else (.22, .18)
        sh = min(2.1, h * .42) if cards else h if reg else min(h, 3.4)
        if not cards and not reg: y += (h - sh) / 2
        c = (w - g * (len(st) - 1)) / len(st)
        iw = c - 2 * pd
        vs = self.same([s['value'] for s in st], iw, sh * .4, 34 if not reg else Big(22), 12, True, t['head'])
        ls = self.same([s['label'] for s in st], iw, max(.2, sh * .36), 15, 11, True)
        ns = self.same([s.get('note') for s in st], iw, max(.17, sh * .18), 11, 9)
        for i, s in enumerate(st):
            f = (t['primary'] if self.dark else t['deep']) if s.get('hot') else self.surface
            self.stack(x + i * (c + g), y, c, sh, [
                dict(txt=s['value'], size=vs, bold=True, font=t['head'], color=self.hot(f) if s.get('hot') else readable(t['primary'], f)),
                dict(txt=s['label'], size=ls, bold=True, color=self.on(f)), dict(txt=s.get('note'), size=ns, color=readable(t['muted'], f, 6.5))], f, pad=pd, align='c')
        if cards: self._cards(cards, x, y + sh + g, w, h - sh - g)

    def l_cards(self, d):
        x, y, w, h = self.frame(d, d.get('dark'))
        cs = d['cards']
        if len(cs) <= 4: return self._cards(cs, x, y, w, h)
        k = math.ceil(len(cs) / 2)
        self._cards(cs[:k], x, y, w, h / 2 - .1)
        self._cards(cs[k:], x, y + h / 2 + .1, w, h / 2 - .1)

    def l_chart(self, d):
        """Biểu đồ gốc + cột ý rút ra. chart: {type, categories, series:[{name, values}], highlight, format}"""
        x, y, w, h = self.frame(d, d.get('dark'))
        pts = d.get('points')
        cwid = w * .62 if pts else w
        self._chart(d['chart'], x, y, cwid, h)
        if pts: self._points(pts, x + cwid + .3, y, w - cwid - .3, h)

    def l_table(self, d):
        """headers, rows, widths, highlight_col, align"""
        x, y, w, h = self.frame(d, d.get('dark'))
        self._table(d['headers'], d['rows'], x, y, w, h, d.get('widths'), hl=d.get('highlight_col'), align=d.get('align'))

    def l_risk(self, d):
        """risks: [{risk, cause, l, i, action}]: điểm = l x i, xếp giảm dần, tô màu"""
        x, y, w, h = self.frame(d, d.get('dark'))
        chip = lambda v: {'text': str(v), 'fill': 'C62828' if v >= 15 else 'F2A33A' if v >= 8 else '7CB87C'}
        head = d.get('headers') or ['Rủi ro', 'Nguyên nhân', 'Khả năng', 'Tác động', 'Điểm', 'Cách xử lý']
        if w < 8.2 and not d.get('headers'):   # ô hẹp: bỏ cột khả năng và tác động, chỉ giữ điểm
            has = w > 6 and any(r.get('cause') for r in d['risks'])
            rows = [[r['risk']] + ([r.get('cause', '')] if has else []) + [chip(r['l'] * r['i']), r['action']] for r in sorted(d['risks'], key=lambda r: -r['l'] * r['i'])]
            self._table(['Rủi ro'] + (['Nguyên nhân'] if has else []) + ['Điểm', 'Cách xử lý'], rows, x, y, w, h, [2.2] + ([2.3] if has else []) + [1.0 if has else 1.1, 3.2])
            return
        rows = [[r['risk'], r.get('cause', ''), str(r['l']), str(r['i']), chip(r['l'] * r['i']), r['action']] for r in sorted(d['risks'], key=lambda r: -r['l'] * r['i'])]
        self._table(head, rows, x, y, w, h, [2.5, 2.8, 1.35, 1.35, .95, 4], align=['l', 'l', 'c', 'c', 'c', 'l'])

    def l_persona(self, d):
        """image, name, facts [..], quote, cards [{title, text}] (tối đa 4)"""
        x, y, w, h = self.frame(d, d.get('dark'))
        iw, nh, kv = 3.6 * max(self.kh, .6), .85 * self.kv, self.kv
        self.picture(x, y, iw, h - nh - .08, d.get('image'), d.get('image_label', 'chân dung nhóm khách hàng'))
        self.card(x, y + h - nh, iw, nh, d['name'], self.t['primary'], size=20, lo=12, bold=True, font=self.t['head'], align='c', anchor='m')
        rx, rw = x + iw + .35 * kv, w - iw - .35 * kv
        qh = 1.1 * kv if d.get('quote') else 0
        if qh: self.text(rx, y, rw, qh - .12, '“' + d['quote'] + '”', 20, 13, italic=True, bold=True, color=self.em, anchor='m')
        fh = .46 * kv + .12 if d.get('facts') else 0
        if fh:
            n = len(d['facts'])
            fw = (rw - .15 * (n - 1)) / n
            fs = self.same(d['facts'], fw - .18, .32 * kv + .02, 13, 9, True)
            for i, f in enumerate(d['facts']): self.card(rx + i * (fw + .15), y + qh, fw, .46 * kv, f, self.surface, fixed=fs, bold=True, align='c', anchor='m', pad=.06, radius=.23)
        yy, hh, cs = y + qh + fh, h - qh - fh, d['cards']
        if len(cs) <= 2: self._cards(cs, rx, yy, rw, hh)
        else:
            self._cards(cs[:2], rx, yy, rw, hh / 2 - .08)
            self._cards(cs[2:4], rx, yy + hh / 2 + .08, rw, hh / 2 - .08)

    def l_insight(self, d):
        """truths: [{label, text}] -> insight. Trái: các sự thật; phải: khối đậm lấp đầy chiều cao."""
        x, y, w, h = self.frame(d, True)
        t, reg, n = self.t, self.region, len(d['truths'])
        g, pd = (.09, .14) if reg else (.2, .22)
        lw, aw = w * .47, .3 if reg else .45
        ch = (h - g * (n - 1)) / n
        ls = 10.5 if reg else 13
        sz = self.same([k['text'] for k in d['truths']], lw - 2 * pd, ch - ls * 1.2 / 72 - .12, 15)
        for i, k in enumerate(d['truths']):
            f = t['pool'][i % len(t['pool'])] if t['style'] == 'neon' else self.surface
            lab = self.on(f) if t['style'] == 'neon' else readable(t['accent'] if self.dark else t['primary'], f)
            self.stack(x, y + i * (ch + g), lw, ch, [dict(txt=k['label'].upper(), size=ls, bold=True, color=lab), dict(txt=k['text'], size=sz, color=self.on(f))], f, pad=pd)
        gx = .1 if reg else .16
        self.box(x + lw + gx, y + h / 2 - aw * .75, aw, aw * 1.5, t['accent'] if self.dark and not t['isdark'] else t['primary'], shape=MSO_SHAPE.CHEVRON)
        rx = x + lw + aw + 2 * gx
        rw, rp = x + w - rx, .25 if reg else .4
        f = t['deep'] if not self.dark else self.lift if t['isdark'] else mix(t['deep'], '000000', .35)
        hs = Big(18) if reg else 28
        qs = self.fit(d['insight'], rw - 2 * rp, h - hs * 1.3 / 72 - .3, Big(17) if reg else 25, 11, True)
        self.stack(rx, y, rw, h, [dict(txt='Insight', size=float(hs), bold=True, font=t['script'], italic=True, color=self.hot(f)), dict(txt=d['insight'], size=float(qs), bold=True, color=self.on(f), accent=self.hot(f))], f, pad=rp, align='c')

    def l_bigidea(self, d):
        """idea, message, why [3 thẻ], image (tùy chọn)"""
        t = self.t
        self.dark = True
        if t['isdark']: self.bg(t['bg'])
        else: self.bg(grad=(mix(t['deep'], '000000', .55), mix(t['deep'], t['primary'], .35)))
        if d.get('image'):
            self.picture(0, 0, W, H, d['image'], rounded=False)
            self.box(0, 0, W, H, '000000', radius=0, alpha=66, name='decor')
            self.bgc = '1C1C1C'
        self.text(1, .45, W - 2, .55, d.get('label', 'Big idea'), 28, 20, bold=True, font=t['script'], italic=True, color=readable(t['accent'], self.bgc), align='c')
        idea = d['idea'].upper() if t['head'] == 'Anton' else d['idea']
        self.text(1, 1.0, W - 2, 1.15, idea, 46, 24, bold=True, font=t['head'], align='c', anchor='m', accent=self.em, sp=1.0, name='Title')
        if d.get('message'): self.text(1.6, 2.2, W - 3.2, .7, d['message'], 18, 13, italic=True, align='c', anchor='m', color='F2F2F5', accent=readable(t['accent'], self.bgc))
        if d.get('why'): self._cards(d['why'], .55, 3.2, W - 1.1, 3.75)

    def l_compare(self, d):
        """Trước/sau, hiện tại/mong muốn. left, right: {title, text}; bridge: chữ trên mũi tên"""
        x, y, w, h = self.frame(d, d.get('dark'))
        t, reg, kv = self.t, self.region, self.kv
        pd = .16 if reg else .3
        g = (2.0 if d.get('bridge') else 1.0) * max(self.kh, .5)
        c = (w - g) / 2
        ts = 12.5 if reg else 20
        sz = self.same([d['left']['text'], d['right']['text']], c - 2 * pd, h - ts * 1.3 / 72 - .2, 18, 11)
        for k, side in enumerate(('left', 'right')):
            f = self.surface if k == 0 else t['primary'] if self.dark else t['deep']
            self.stack(x + k * (c + g), y, c, h, [dict(txt=d[side]['title'], size=ts, bold=True, font=t['head'], color=self.hot(f) if k else readable(t['primary'], f)),
                                                  dict(txt=d[side]['text'], size=sz, color=self.on(f), accent=self.hot(f))], f, pad=pd)
        self.box(x + c + .14 * self.kh, y + h / 2 - .42 * kv, g - .28 * self.kh, .84 * kv, t['accent'], shape=MSO_SHAPE.RIGHT_ARROW)
        if d.get('bridge'): self.text(x + c + .04, y + h / 2 - 1.5 * kv, g - .08, 1.0 * kv, d['bridge'], 13, 10, bold=True, align='c', anchor='b', color=self.em)

    def l_flow(self, d):
        """steps: [{title, text, result}], 3-7 bước"""
        x, y, w, h = self.frame(d, d.get('dark'))
        st, t, g = d['steps'], self.t, .1
        n = len(st)
        c = (w - g * (n - 1)) / n
        hh, pd = .8 if not self.region else .5, .16 if not self.region else .09
        rh = 1.15 * max(self.kv, .42) if any(s.get('result') for s in st) else 0
        gp = .15 * self.kv
        bh = h - hh - gp - (rh + .34 * self.kv if rh else 0)
        ts = self.same([s['title'] for s in st], c - .5, hh - .1, 16, 10, True)
        sz = self.same([s['text'] for s in st], c - 2 * pd - .02, bh - .12, 15)
        rs = self.same([s.get('result') for s in st], c - .2, rh - .1, 14, 11, True) if rh else 0
        for i, s in enumerate(st):
            xx = x + i * (c + g)
            f = t['pool'][i % len(t['pool'])] if t['style'] == 'neon' else mix(t['deep'], t['primary'], i / max(n - 1, 1))
            sp = self.box(xx, y, c + (.06 if i < n - 1 else 0), hh, f, shape=MSO_SHAPE.CHEVRON if i else MSO_SHAPE.PENTAGON)
            sp.adjustments[0] = .22
            self.text(xx + (.24 if i else .1), y, c - .42, hh, s['title'], fixed=ts, bold=True, color=self.on(f), align='c', anchor='m')
            self.card(xx, y + hh + gp, c, bh, s['text'], self.surface, fixed=sz, pad=pd, anchor='m', accent=readable(t['primary'], self.surface))
            if s.get('result'):
                self.box(xx + c / 2 - .2 * self.kv, y + hh + gp + bh + .07 * self.kv, .4 * self.kv, .2 * self.kv, t['accent'], shape=MSO_SHAPE.FLOWCHART_MERGE)
                self.card(xx, y + h - rh, c, rh, s['result'], None, t['primary'], lw=1.5, fixed=rs, bold=True, align='c', anchor='m', pad=.1, color=self.ink, accent=self.em)

    def l_phases(self, d):
        """Deployment plan. phases: [{name, time}], rows: [{label, cells: [...], hot}]. Một ô duy nhất = trải hết các giai đoạn."""
        x, y, w, h = self.frame(d, d.get('dark', self.t['style'] == 'editorial'))
        t, n, lw, g, hh, rows = self.t, len(d['phases']), max(1.0, 1.85 * self.kh), .1 if not self.region else .06, .8 if not self.region else .46, d['rows']
        c = (w - lw - g * n) / n
        for i, p in enumerate(d['phases']):
            k = i / max(n - 1, 1)
            f = t['pool'][i % len(t['pool'])] if t['style'] == 'neon' else mix(t['primary'], t['accent'], k * .7) if self.dark else mix(t['deep'], t['primary'], k)
            xx = x + lw + g + i * (c + g)
            self.box(xx, y, c, hh, f, shape=MSO_SHAPE.PENTAGON).adjustments[0] = .2
            self.text(xx + .1, y, c - .4, hh, f"**{p['name']}**" + (f"\n{p['time']}" if p.get('time') else ''), 15, 10, color=self.on(f), anchor='m', align='c', sp=1.0)
        avail = h - hh - g * len(rows)

        def need(s):
            return [max([nlines(as_text(k), s, (c if len(r['cells']) > 1 else w - lw - g) - .32, bool(r.get('hot'))) for k in r['cells']]
                        + [nlines(r['label'], min(13, s + 1), lw - .2, True)]) * s * 1.25 / 72 + (.18 if not self.region else .1) for r in rows]
        sz = min(14, self.cap)
        while sz > self.lo and sum(need(sz)) > avail: sz -= .5
        hs = need(sz)
        if sum(hs) > avail * 1.03: self.note(f'bảng triển khai quá dài (cần {sum(hs):.1f}", có {avail:.1f}")')
        ex, yy = max(0, avail - sum(hs)) / len(rows), y + hh + g
        for r, rh in zip(rows, hs):
            rh, hot, cells = rh + ex, bool(r.get('hot')), r['cells']
            self.card(x, yy, lw, rh, r['label'], t['primary'] if self.dark else t['deep'], size=13, lo=10, bold=True, align='c', anchor='m', pad=.08)
            cc = c if len(cells) > 1 else w - lw - g
            f = self.lift if hot else self.surface
            for i, k in enumerate(cells):
                self.card(x + lw + g + i * (c + g), yy, cc, rh, k, f, t['primary'] if hot else None, fixed=sz, bold=hot, anchor='m', align='c' if hot or len(cells) == 1 else 'l', pad=.14, accent=readable(t['primary'], f))
            yy += rh + g

    def l_gantt(self, d):
        """periods: ['T1', ...], tasks: [{name, start, end, group, label}] (chỉ số cột từ 0), milestones: [{at, label}]"""
        x, y, w, h = self.frame(d, d.get('dark'))
        t, ps, ts, ms, lw, hh = self.t, d['periods'], d['tasks'], d.get('milestones'), 3.0 * max(self.kh, .5), .4 if not self.region else .26
        c = (w - lw) / len(ps)
        rh = min(.62, (h - hh - (.55 if ms else 0)) / len(ts))
        if rh < (.28 if not self.region else .2): self.note('gantt quá nhiều dòng, nên tách slide')
        groups = list(dict.fromkeys(k.get('group', '') for k in ts))
        colors = [t['primary'], t['accent'], '8E7CFF' if self.dark else t['deep'], mix(t['primary'], '888888', .5)]
        for i, k in enumerate(ts):
            if i % 2 == 0: self.box(x, y + hh + i * rh, w, rh, mix(self.bgc, self.ink, .05), radius=0)
        for i, p in enumerate(ps):
            self.card(x + lw + i * c, y, c - .03, hh, p, t['primary'] if self.dark else t['deep'], radius=0, size=12, lo=8, bold=True, align='c', anchor='m', pad=.02)
            if i: self.line(x + lw + i * c - .015, y + hh, x + lw + i * c - .015, y + hh + rh * len(ts), mix(self.bgc, self.ink, .15), .75)
        for i, k in enumerate(ts):
            yy = y + hh + i * rh
            self.text(x, yy, lw, rh, k['name'], 13, 9, bold=True, anchor='m', pad=.1)
            self.card(x + lw + k['start'] * c + .04, yy + rh * .15, (k['end'] - k['start'] + 1) * c - .1, rh * .7, k.get('label') or ' ', colors[groups.index(k.get('group', '')) % 4],
                      size=11, lo=8, bold=True, align='c', anchor='m', pad=.04, radius=.1)
        if ms:
            yy = y + hh + rh * len(ts) + .06
            self.text(x, yy, lw - .5, .34, d.get('milestone_label', 'Mốc chính'), 12, 10, bold=True, color=self.em, pad=.1, anchor='m')
            for m in ms:
                mx, tw = x + lw + (m['at'] + .5) * c, 1.9
                self.box(mx - .09, yy + .02, .18, .18, t['accent'], shape=MSO_SHAPE.DIAMOND)
                self.text(min(max(mx - tw / 2, x + lw - .4), x + w - tw), yy + .21, tw, .25, m['label'], 10, 8, bold=True, align='c')

    def l_tactic(self, d):
        """Key hook, tactic. blocks: [{label, text}], mockups: [{image, label, frame, caption}] (1-3), tag"""
        x, y, w, h = self.frame(d, d.get('dark'))
        t, bs, ms, g = self.t, d['blocks'], d['mockups'], .16 * self.kv
        hd, pd = (.42, .2) if not self.region else (.28, .12)
        lw = w * d.get('split', .42 if len(ms) > 1 else .52)
        oy = .66 * max(self.kv, .6) if d.get('tag') else 0
        if oy: self.card(x, y, lw, oy - .1, d['tag'], t['primary'], size=17, lo=12, bold=True, anchor='m', pad=.2)
        ls = 10.5 if self.region else 13
        need = [nlines(as_text(b['text']), 12, lw - 2 * pd) * 12 * 1.2 / 72 + .42 for b in bs]   # ô cao theo lượng chữ
        tot = h - oy - g * (len(bs) - 1)
        hs = [tot * k / sum(need) for k in need]
        sz = min(self.fit(as_text(b['text']), lw - 2 * pd, k - ls * 1.2 / 72 - .16, 15) for b, k in zip(bs, hs))
        yy, f = y + oy, self.surface
        for i, (b, k) in enumerate(zip(bs, hs)):
            c = t['pool'][i % len(t['pool'])] if t['style'] == 'neon' else t['primary']
            self.stack(x, yy, lw, k, [dict(txt=b['label'].upper(), size=ls, bold=True, color=readable(c, f)), dict(txt=b['text'], size=sz, color=self.on(f), accent=readable(t['primary'], f))],
                       f, c if t['style'] == 'neon' else None, 1.5, pad=pd)
            yy += k + g
        n, rx, rw, mg = len(ms), x + lw + .35 * self.kh, w - lw - .35 * self.kh, .22 * self.kh
        mw = (rw - mg * (n - 1)) / n
        cap = .55 * max(self.kv, .6) if any(m.get('caption') for m in ms) else 0
        for i, m in enumerate(ms):
            mh, pw, xx = h - cap, mw, rx + i * (mw + mg)
            if m.get('frame') == 'phone':
                pw = min(mw, mh / 2.05)
                mh = pw * 2.05
            elif m.get('frame') == 'browser': mh = min(mh, mw * .72)
            top = y + (h - cap - mh) / 2
            self.picture(xx + (mw - pw) / 2, top, pw, mh, m.get('image'), m.get('label', 'mockup'), m.get('frame'))
            if m.get('caption'): self.text(xx, top + mh + .08, mw, cap - .08, m['caption'], 12, 10, bold=True, align='c', color=self.em)

    def l_budget(self, d):
        """headers, rows, total, chart (doughnut), kpis [{value, label}]"""
        x, y, w, h = self.frame(d, d.get('dark'))
        t, kp, oy, f, kh_ = self.t, d.get('kpis'), 0, self.surface, 1.15 if not self.region else .72
        if kp:
            n, g = len(kp), .2
            c = (w - g * (n - 1)) / n
            vs = self.same([k['value'] for k in kp], c - .2, kh_ * .48, 28, 14, True)
            for i, k in enumerate(kp):
                self.box(x + i * (c + g), y, c, kh_, f)
                self.text(x + i * (c + g), y + kh_ * .05, c, kh_ * .52, k['value'], fixed=vs, bold=True, font=t['head'], color=readable(t['primary'], f), align='c', anchor='m')
                self.text(x + i * (c + g), y + kh_ * .58, c, kh_ * .4, k['label'], 12, 10, color=self.on(f), align='c', pad=.1)
            oy = kh_ + (.2 if not self.region else .1)
        cwid = w * .36 if d.get('chart') else 0
        rows = [list(r) for r in d['rows']]
        if d.get('total'): rows.append([{'text': str(k), 'fill': self.lift} for k in d['total']])
        self._table(d['headers'], rows, x, y + oy, w - cwid - (.3 if cwid else 0), h - oy, d.get('widths'), align=d.get('align'))
        if cwid: self._chart({'type': 'doughnut', **d['chart']}, x + w - cwid, y + oy, cwid, h - oy)

    def l_swot(self, d):
        """s, w, o, t: mỗi mục một danh sách"""
        x, y, w, h = self.frame(d, d.get('dark'))
        t, g, its, f = self.t, .16 * self.kv, [d['s'], d['w'], d['o'], d['t']], self.surface
        c, r, lw, pd = (w - g) / 2, (h - g) / 2, .95 * max(self.kh, .45), .2 if not self.region else .1
        sz = self.same(its, c - lw - 2 * pd - .08, r - .14, 15)
        cols = t['pool'] if t['style'] in ('neon', 'brand') else [t['deep'], mix(t['deep'], t['primary'], .5), t['primary'], mix(t['primary'], '555555', .45)]
        for i, (L, it) in enumerate(zip('SWOT', its)):
            left = i % 2 == 0
            xx, yy = x + (i % 2) * (c + g), y + (i // 2) * (r + g)
            self.box(xx, yy, c, r, f)
            self.card(xx if left else xx + c - lw, yy, lw, r, L, cols[i % len(cols)], size=46 * max(self.kv, .55), lo=16, bold=True, font=t['head'], align='c', anchor='m', pad=.02)
            self.text(xx + (lw + .04 if left else 0), yy, c - lw - .04, r, it, fixed=sz, color=self.on(f), pad=pd, anchor='m', accent=readable(t['primary'], f))

    def l_map(self, d):
        """Bản đồ định vị. axes: {left, right, top, bottom}, items: [{name, x, y, hot}] (0..100), points"""
        x, y, w, h = self.frame(d, d.get('dark'))
        t, a, f = self.t, d['axes'], self.surface
        mw = w * .6 if d.get('points') else w
        self.box(x, y, mw, h, f)
        cx, cy, c = x + mw / 2, y + h / 2, readable(t['muted'], f)
        self.line(x + .2, cy, x + mw - .2, cy, c, 1.5, arrow=True)
        self.line(cx, y + h - .2, cx, y + .2, c, 1.5, arrow=True)
        self.text(x + .15, cy + .05, 2, .3, a['left'], 11, 9, bold=True, color=c)
        self.text(x + mw - 2.15, cy + .05, 2, .3, a['right'], 11, 9, bold=True, color=c, align='r')
        self.text(cx + .1, y + .1, 2.4, .3, a['top'], 11, 9, bold=True, color=c)
        self.text(cx + .1, y + h - .38, 2.4, .3, a['bottom'], 11, 9, bold=True, color=c)
        for k in d['items']:
            fz = 13 if not self.region else 10
            bw, bh = .3 + sum(cw(q, True) for q in k['name']) * fz / 72, (.56 if k.get('hot') else .42) * (1 if not self.region else .65)
            px = min(max(x + mw * k['x'] / 100 - bw / 2, x + .1), x + mw - bw - .1)
            py = min(max(y + h * (1 - k['y'] / 100) - bh / 2, y + .4), y + h - bh - .4)
            self.card(px, py, bw, bh, k['name'], t['primary'] if k.get('hot') else mix(self.bgc, self.ink, .2), size=fz, lo=9, bold=True, align='c', anchor='m', pad=.05, radius=.2)
        if d.get('points'): self._points(d['points'], x + mw + .3, y, w - mw - .3, h)

    # ------------------------------------------------------------ slide ghép nhiều khối
    def l_grid(self, d):
        """Slide đặc nội dung: chia hàng, mỗi hàng chia cột, mỗi ô là một khối.
        grid: [{h: 3, cols: [{w: 5, heading, layout, ...}, {w: 7, stack: [{h, ...}, {h, ...}]}]}]"""
        x, y, w, h = self.frame(d, d.get('dark'))
        g, rows = .13, d['grid']
        tot = h - g * (len(rows) - 1)
        rh = [tot * r.get('h', 1) / sum(q.get('h', 1) for q in rows) for r in rows]
        for r, hh in zip(rows, rh):
            cols, xx = r['cols'], x
            tw, sw = w - g * (len(cols) - 1), sum(c.get('w', 1) for c in cols)
            for c in cols:
                ww = tw * c.get('w', 1) / sw
                if 'stack' in c:
                    st, yy = c['stack'], y
                    th, ss = hh - g * (len(st) - 1), sum(q.get('h', 1) for q in st)
                    for q in st:
                        qh = th * q.get('h', 1) / ss
                        self.panel(q, xx, yy, ww, qh)
                        yy += qh + g
                else: self.panel(c, xx, y, ww, hh)
                xx += ww + g
            y += hh + g

    def panel(self, b, x, y, w, h):
        """Một ô: nhãn nhỏ (heading) + khối. Khối là layout bất kỳ có vùng nội dung, hoặc text, quote, image."""
        t = self.t
        kind = b.get('layout') or ('image' if 'image' in b or 'image_label' in b else 'text')
        if kind not in ('text', 'quote', 'image') and (not hasattr(self, 'l_' + kind) or kind in ('cover', 'closing', 'section', 'statement', 'bigidea', 'grid')):
            sys.exit(f'slide {self.no}: khối "{kind}" không ghép được vào grid. Xem references/spec.md')
        self.lo, self.cap = 9, b.get('size', 13 if kind != 'text' or h < 1.9 else 14.5)
        self.region = (x, y, w, h)
        hot = kind == 'quote' or b.get('hot')
        f = (t['primary'] if self.dark else t['deep']) if hot else self.surface
        if kind in ('text', 'quote'): self.box(x, y, w, h, f, radius=0 if b.get('heading') else None)
        if b.get('heading'):
            bar = t['primary'] if not hot else mix(f, 'FFFFFF' if lum(f) < .4 else '000000', .18)
            hs = b.get('heading_style', self.heading)
            if t['style'] == 'neon' and not hot: bar = t['accent']
            if hs == 'bar' or kind in ('text', 'quote') and hs != 'plain': self.card(x, y, w, .29, b['heading'], bar, size=11.5, lo=9, bold=True, align='c', anchor='m', pad=.1, radius=0)
            elif hs == 'chip':
                bar = bar if t['style'] != 'editorial' or self.dark else t['primary']
                tw = min(w, .34 + sum(cw(q, True) for q in plain(b['heading'])) * 11 / 72)
                self.line(x, y + .145, x + w, y + .145, mix(self.bgc, self.em, .45), 1.25)
                self.card(x, y, tw, .29, b['heading'], bar, size=11, lo=9, bold=True, align='c', anchor='m', pad=.06, radius=.14)
            else:   # plain: chữ đậm căn trái, gạch chân hết bề ngang khối
                self.text(x, y, w, .26, b['heading'], 11.5, 9, bold=True, color=self.em if kind not in ('text', 'quote') else self.hot(f) if hot else readable(bar, f), pad=0 if kind not in ('text', 'quote') else .12, anchor='m')
                self.line(x, y + .28, x + w, y + .28, mix(self.bgc, self.em, .7), 1.5)
            gp = .29 if kind in ('text', 'quote') or hs == 'bar' and kind in ('table', 'risk') else .36   # bảng và khối chữ nối liền với nhãn
            y, h = y + gp, h - gp
        if kind == 'image': self.picture(x, y, w, h, b.get('image'), b.get('image_label', 'ảnh minh họa'), b.get('frame'))
        elif kind == 'text': self.text(x, y, w, h, b['text'], self.cap, 9, color=self.on(f), pad=.12, accent=readable(t['accent'] if hot else t['primary'], f), anchor='m')
        elif kind == 'quote': self.text(x, y, w, h, b['text'], Big(16), 10, bold=True, color=self.on(f), pad=.18, align=b.get('align', 'c'), anchor='m', accent=readable(t['accent'], f))
        else:
            self.region = (x, y, w, h)
            getattr(self, 'l_' + kind)(b)
        if b.get('source'): self.note('nguồn của khối trong grid: ghi ở "source" của slide, không ghi trong khối')
        self.region, self.kh, self.kv, self.lo, self.cap = None, 1.0, 1.0, MIN_BODY, 99

    # ------------------------------------------------------------
    def build(self, out):
        lim = self.spec.get('limit')
        if lim:
            before = len(self.spec['slides'])
            self.spec['slides'], said = compact(self.spec['slides'], int(lim))
            print(f'Giới hạn {lim} slide: {before} → {len(self.spec["slides"])} slide')
            for k in said: print('  CẦN XEM |', k)
        for d in self.spec['slides']:
            self.no += 1
            fn = getattr(self, 'l_' + d.get('layout', ''), None)
            if not fn:
                sys.exit(f'slide {self.no}: layout "{d.get("layout")}" không có. Chọn: ' + ', '.join(sorted(k[2:] for k in dir(self) if k.startswith('l_'))))
            self.s = self.prs.slides.add_slide(self.prs.slide_layouts[6])
            try:
                fn(d)
            except KeyError as e:
                sys.exit(f'slide {self.no} ({d["layout"]}): thiếu trường {e}. Xem references/spec.md')
            if d.get('notes'): self.s.notes_slide.notes_text_frame.text = d['notes']
        self.prs.core_properties.title = plain(self.spec.get('title', ''))
        self.prs.core_properties.author = self.spec.get('author', '')
        self.prs.save(out)
        print(f'Đã dựng {out}: {self.no} slide, style {self.t["style"]}, font {self.t["head"]} / {self.t["body"]}')
        for k in self.warn: print('  CẦN SỬA |', k)
        for k in self.hints: print('  GỢI Ý   |', k)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('spec')
    ap.add_argument('out')
    ap.add_argument('--style', choices=list(STYLES), help='thử kiểu khác mà không sửa JSON')
    ap.add_argument('--brand', help='thử màu chủ đạo khác, ví dụ 0066CC')
    ap.add_argument('--font', help='bộ font: ' + ', '.join(FONTS) + ', hoặc tên một font bất kỳ')
    ap.add_argument('--limit', type=int, help='số slide tối đa: tự gộp các slide cùng section thành slide ghép')
    ap.add_argument('--slides', help='chỉ dựng vài slide để xem trước, ví dụ 1,4,7')
    a = ap.parse_args()
    with open(a.spec, encoding='utf-8') as fh: spec = json.load(fh)
    for k in ('style', 'brand', 'limit'):
        if getattr(a, k): spec[k] = getattr(a, k)
    if a.font: spec['fonts'] = a.font
    if a.slides:
        spec['sections'] = spec.get('sections') or list(dict.fromkeys(x['section'] for x in spec['slides'] if x.get('section')))
        spec['slides'] = [spec['slides'][int(i) - 1] for i in a.slides.split(',')]
    Deck(spec, os.path.dirname(os.path.abspath(a.spec))).build(a.out)
