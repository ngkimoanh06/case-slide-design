"""case_layouts.py: bố cục cho case vận hành, logistics, ESG, chiến lược, tài chính.

Được trộn vào lớp Deck của build_deck.py. Mọi layout ở đây đứng riêng một slide hoặc nằm trong grid đều được.
"""
import math

from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

GOOD, BAD = '2E9E5B', 'D0453B'


class CaseLayouts:
    # ------------------------------------------------------------ tiện ích
    def _side(self, d, x, y, w, h, share=.64):
        """Có points thì chừa cột bên phải cho phần rút ra, trả về bề ngang còn lại."""
        if not d.get('points'): return w
        mw = w * share
        self._points(d['points'], x + mw + .2, y, w - mw - .2, h)
        return mw

    def _vtext(self, x, y, w, h, txt, size, color):
        """Chữ xoay dọc, đọc từ dưới lên, nằm trong khung (x, y, w, h)."""
        tb = self.s.shapes.add_textbox(Inches(x + w / 2 - h / 2), Inches(y + h / 2 - w / 2), Inches(h), Inches(w))
        tb.rotation = 270
        self.text(0, 0, h, w, txt, size, 9, bold=True, align='c', anchor='m', color=color, into=tb)

    def _pick(self, i, n=1):
        t = self.t
        return t['pool'][i % len(t['pool'])] if t['style'] == 'neon' else self.mix(t['deep'] if not self.dark else t['primary'], t['primary'] if not self.dark else t['accent'], i / max(n - 1, 1) * (1 if not self.dark else .6))

    # ------------------------------------------------------------ chiến lược, mua hàng
    def l_matrix(self, d):
        """Ma trận hai trục. axes: {x, y}, quads: 4 ô theo thứ tự trên-trái, trên-phải, dưới-trái, dưới-phải: [{title, text, hot}], points"""
        x, y, w, h = self.frame(d, d.get('dark'))
        w = self._side(d, x, y, w, h)
        t, reg = self.t, self.region
        ax, g = (.3, .07) if reg else (.45, .12)
        c, r = (w - ax - 2 * g) / 2, (h - ax - 2 * g) / 2
        col = t['primary']
        self.box(x, y, ax, h - ax, col, shape=MSO_SHAPE.UP_ARROW).adjustments[0] = .72
        self._vtext(x, y + .3, ax, h - ax - .3, d['axes']['y'], 11 if reg else 13, self.on(col))
        self.box(x + ax, y + h - ax, w - ax, ax, col, shape=MSO_SHAPE.RIGHT_ARROW).adjustments[0] = .72
        self.text(x + ax, y + h - ax, w - ax - .3, ax, d['axes']['x'], 11 if reg else 13, 9, bold=True, align='c', anchor='m', color=self.on(col))
        pd, ts = (.12, 11.5) if reg else (.2, 16)
        sz = self.same([q.get('text') for q in d['quads']], c - 2 * pd, r - ts * 1.25 / 72 - .12, 15)
        for i, q in enumerate(d['quads']):
            f = (t['deep'] if not self.dark else self.lift) if q.get('hot') else self.surface
            self.stack(x + ax + g + (i % 2) * (c + g), y + (i // 2) * (r + g), c, r, [
                dict(txt=q['title'], size=ts, bold=True, color=self.hot(f) if q.get('hot') else self.readable(t['primary'], f)),
                dict(txt=q.get('text'), size=sz, color=self.on(f), accent=self.hot(f))], f, pad=pd)

    def l_score(self, d):
        """Chọn phương án có trọng số. criteria: [{name, weight}], options: [{name, scores: [0-4], hot}]. Tự tính tổng, xếp hạng, vẽ vòng Harvey."""
        x, y, w, h = self.frame(d, d.get('dark'))
        w = self._side(d, x, y, w, h, .7)
        cr, op = d['criteria'], d['options']
        tot = sum(c.get('weight', 1) for c in cr)
        sc = [sum(s * c.get('weight', 1) for s, c in zip(o['scores'], cr)) / tot / 4 * 100 for o in op]
        best = next((i for i, o in enumerate(op) if o.get('hot')), sc.index(max(sc)))
        if sc[best] < max(sc): self.note(f'phương án được chọn "{op[best]["name"]}" không phải điểm cao nhất, cần giải thích hoặc sửa điểm')
        ball = lambda s: {'text': '○◔◑◕●'[max(0, min(4, round(s)))], 'font': 'Segoe UI Symbol', 'size': 26 if not self.region else 20}
        rows = [[f"{c['name']} ({c.get('weight', 1) / tot:.0%})"] + [ball(o['scores'][k]) for o in op] for k, c in enumerate(cr)]
        rows.append([{'text': d.get('total_label', 'Điểm tổng'), 'fill': self.lift}] + [{'text': f'{v:.0f}', 'fill': self.lift if i != best else self.t['primary']} for i, v in enumerate(sc)])
        self._table([d.get('corner', 'Tiêu chí (trọng số)')] + [o['name'] for o in op], rows, x, y, w, h, [2] + [1.2] * len(op), hl=best + 1)

    def l_tree(self, d):
        """Cây vấn đề, cây động lực. root: "..." , branches: [{name, hot, children: ["..." hoặc {name, hot}]}]"""
        x, y, w, h = self.frame(d, d.get('dark'))
        w = self._side(d, x, y, w, h, .72)
        t, reg, br = self.t, self.region, d['branches']
        g, vg = (.35, .07) if reg else (.6, .12)
        rw, bw = w * .2, w * .3
        lw = w - rw - bw - 2 * g
        n = sum(max(1, len(b.get('children', []))) for b in br)
        lh = (h - vg * (n - 1)) / n
        leaves = [c if isinstance(c, dict) else {'name': c} for b in br for c in b.get('children', [])]
        ls, bs = self.same([c['name'] for c in leaves], lw - .3, lh - .06, 15), 13 if reg else 16
        bs = self.same([b['name'] for b in br], bw - .24, max(.3, h / len(br) * .6), bs, 10, True)
        rf, lc = t['deep'] if not self.dark else t['primary'], self.mix(self.bgc, self.em, .6)
        self.card(x, y + h * .2, rw, h * .6, d['root'], rf, size=14 if reg else 19, lo=10, bold=True, align='c', anchor='m', accent=self.hot(rf))
        yy, mids = y, []
        for i, b in enumerate(br):
            ch = [c if isinstance(c, dict) else {'name': c} for c in b.get('children', [])]
            k = max(1, len(ch))
            hh = lh * k + vg * (k - 1)
            bh = min(hh, 1.1 if not reg else .62)
            bx, by = x + rw + g, yy + (hh - bh) / 2
            f = t['primary'] if b.get('hot') else self.mix(self.bgc, t['primary'], .28) if not self.dark else self.surface
            self.card(bx, by, bw, bh, b['name'], f, fixed=bs, bold=True, align='c', anchor='m', pad=.1)
            mids.append(by + bh / 2)
            for j, c in enumerate(ch):
                ly = yy + j * (lh + vg)
                lf = self.lift if c.get('hot') else self.surface
                self.card(bx + bw + g, ly, lw, lh, c['name'], lf, t['primary'] if c.get('hot') else None, fixed=ls, bold=bool(c.get('hot')), anchor='m', pad=.14, accent=self.readable(t['primary'], lf))
                self.line(bx + bw + g / 2, ly + lh / 2, bx + bw + g, ly + lh / 2, lc)
            if ch:
                self.line(bx + bw, by + bh / 2, bx + bw + g / 2, by + bh / 2, lc)
                if k > 1: self.line(bx + bw + g / 2, yy + lh / 2, bx + bw + g / 2, yy + hh - lh / 2, lc)
            self.line(x + rw + g / 2, mids[-1], bx, mids[-1], lc)
            yy += hh + vg
        self.line(x + rw, y + h / 2, x + rw + g / 2, y + h / 2, lc)
        self.line(x + rw + g / 2, min(mids + [y + h / 2]), x + rw + g / 2, max(mids + [y + h / 2]), lc)

    # ------------------------------------------------------------ vận hành, logistics
    def l_network(self, d):
        """Mạng lưới cung ứng. tiers: [{name, nodes: ["..." hoặc {name, note, hot}]}], links: [["từ", "đến", "nhãn"]] (bỏ trống = nối hết), points"""
        x, y, w, h = self.frame(d, d.get('dark'))
        w = self._side(d, x, y, w, h, .72)
        t, reg, ts = self.t, self.region, d['tiers']
        n, hd = len(ts), .3 if reg else .44
        g = .6 if reg else 1.15
        c = (w - g * (n - 1)) / n
        pos, vg = {}, .1 if reg else .18
        nodes = [[q if isinstance(q, dict) else {'name': q} for q in k['nodes']] for k in ts]
        most = max(map(len, nodes))
        nh = min((h - hd - .12 - vg * (most - 1)) / most, .95 if reg else 1.25)
        sz = self.same([q['name'] for k in nodes for q in k], c - .2, nh * (.5 if any(q.get('note') for k in nodes for q in k) else .85), 14, 10, True)
        ns = self.same([q.get('note') for k in nodes for q in k], c - .2, nh * .42, 11, 9)
        for i, (k, ns_) in enumerate(zip(ts, nodes)):
            cx = x + i * (c + g)
            f = self._pick(i, n)
            self.card(cx, y, c, hd, k['name'], f, size=13, lo=9, bold=True, align='c', anchor='m', pad=.06, radius=0)
            tot = nh * len(ns_) + vg * (len(ns_) - 1)
            top = y + hd + .12 + (h - hd - .12 - tot) / 2
            for j, q in enumerate(ns_): pos[q['name']] = (cx, top + j * (nh + vg), i, q)
        links = d.get('links') or [[a['name'], b['name']] for i in range(n - 1) for a in nodes[i] for b in nodes[i + 1]]
        for lk in links:
            if lk[0] not in pos or lk[1] not in pos:
                self.note(f'link "{lk[0]}" → "{lk[1]}" không khớp tên nút')
                continue
            (ax, ay, _, a), (bx, by, _, b) = pos[lk[0]], pos[lk[1]]
            hot = a.get('hot') and b.get('hot')
            x1, y1, x2, y2 = ax + c, ay + nh / 2, bx, by + nh / 2
            self.line(x1, y1, x2, y2, self.em if hot else self.mix(self.bgc, self.ink, .4), 2.5 if hot else 1.25, arrow=True)
            if len(lk) > 2:
                lw, lh = min(g * .8, .8), .24
                flat = abs(y1 - y2) < .15   # đường ngang thì đặt nhãn phía trên, không che mũi tên
                self.card((x1 + x2) / 2 - lw / 2, (y1 + y2) / 2 - (lh + .04 if flat else lh / 2), lw, lh, lk[2], self.bgc, size=10, lo=8, bold=True, align='c', anchor='m', pad=.01, color=self.em, radius=0)
        for cx, ty, _, q in pos.values():
            f = (t['primary'] if self.dark else t['deep']) if q.get('hot') else self.surface
            self.stack(cx, ty, c, nh, [dict(txt=q['name'], size=sz, bold=True, color=self.on(f)), dict(txt=q.get('note'), size=ns, color=self.on(f))], f, None if q.get('hot') else t['line'], pad=.1, align='c')

    def l_waterfall(self, d):
        """Bắc cầu chi phí, lợi nhuận. steps: [{name, value, total: true}] (total = cột tổng), lower_is_better, format, points"""
        x, y, w, h = self.frame(d, d.get('dark'))
        w = self._side(d, x, y, w, h)
        st, run = d['steps'], 0
        base, up, down, tot = [], [], [], []
        for s in st:
            v = s['value']
            if s.get('total'):
                run = v if v is not None else run
                b, u, dn, tt = 0, 0, 0, run
            else:
                b, u, dn, tt = min(run, run + v), max(v, 0), max(-v, 0), 0
                run += v
            if b < 0 or run < 0: self.note('waterfall có lũy kế âm, nên dùng chart column với "posneg": true')
            for lst, q in zip((base, up, down, tot), (b, u, dn, tt)): lst.append(q)
        cd = CategoryChartData()
        cd.categories = [s['name'] for s in st]
        peak = max(a + b + c + e for a, b, c, e in zip(base, up, down, tot))
        small = [0 < max(b, c, e) < peak * .1 for b, c, e in zip(up, down, tot)]   # cột mỏng: ghi số phía trên thay vì đè lên cột
        for nm, v in (('Nền', base), ('Tăng', up), ('Giảm', down), ('Tổng', tot), ('Nhãn', [peak * .1 if q else 0 for q in small])): cd.add_series(nm, v)
        ch = self.s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED, Inches(x), Inches(y), Inches(w), Inches(h), cd).chart
        ch.has_legend = ch.has_title = False
        fs = 12 if not self.region else 10
        ch.font.size, ch.font.name = Pt(fs), self.t['body']
        ch.font.color.rgb = self.rgbc(self.ink)
        va, ca = ch.value_axis, ch.category_axis
        va.visible = va.has_major_gridlines = ca.has_major_gridlines = False
        va.minimum_scale, va.maximum_scale = 0, max(a + b + c + e for a, b, c, e in zip(base, up, down, tot)) * 1.12
        ca.format.line.color.rgb = self.rgbc(self.mix(self.bgc, self.ink, .35))
        p = ch.plots[0]
        p.gap_width, p.overlap = 40, 100
        low = d.get('lower_is_better')
        p.series[4].format.fill.background()
        cols = [None, BAD if low else GOOD, GOOD if low else BAD, self.t['deep'] if not self.dark else self.t['primary']]
        fmt = d.get('format', '{:,.0f}')
        for i, (sr, col) in enumerate(zip(p.series, cols)):
            if col is None:
                sr.format.fill.background()
                continue
            sr.format.fill.solid()
            sr.format.fill.fore_color.rgb = self.rgbc(col)
            for k, v in enumerate((None, up, down, tot)[i]):
                if not v: continue
                lab = (p.series[4] if small[k] else sr).points[k].data_label
                tf = lab.text_frame
                tf.text = ('+' if i == 1 else '−' if i == 2 else '') + fmt.format(v).translate(str.maketrans(',.', '.,'))
                r = tf.paragraphs[0].runs[0].font
                r.size, r.bold, r.name = Pt(fs), True, self.t['body']
                r.color.rgb = self.rgbc(self.ink if small[k] else self.on(col))
                lab.position = XL_LABEL_POSITION.INSIDE_BASE if small[k] else XL_LABEL_POSITION.CENTER

    def l_journey(self, d):
        """Hành trình khách hàng hoặc quy trình as-is. stages: [".."], rows: [{label, cells}], mood: [1..5], mood_label, mood_notes: [..]"""
        x, y, w, h = self.frame(d, d.get('dark'))
        t, reg, st, mood = self.t, self.region, d['stages'], d.get('mood')
        mh = min(1.35, max(.78, h * .3)) if mood else 0
        keep = self.region
        n, lw, g = len(st), max(1.0, 1.85 * self.kh), .1 if not reg else .06
        self.region = (x, y, w, h - mh)
        self.l_phases({'phases': [{'name': q} if isinstance(q, str) else q for q in st], 'rows': d['rows']})
        self.region = keep
        if not mood: return
        c = (w - lw - g * n) / n
        by, bh = y + h - mh + .1, mh - .1
        self.card(x, by, lw, bh, d.get('mood_label', 'Cảm xúc'), t['primary'] if self.dark else t['deep'], size=13, lo=10, bold=True, align='c', anchor='m', pad=.08)
        self.box(x + lw + g, by, w - lw - g, bh, self.surface)
        notes = d.get('mood_notes') or [''] * n
        pt = [(x + lw + g + i * (c + g) + c / 2, by + bh * (.82 - (m - 1) / 4 * .64)) for i, m in enumerate(mood)]
        for a, b in zip(pt, pt[1:]): self.line(*a, *b, self.em, 2.5)
        for (px, py), m, nt in zip(pt, mood, notes):
            col = GOOD if m >= 4 else 'F2A33A' if m == 3 else BAD
            self.box(px - .11, py - .11, .22, .22, col, self.bgc, 1.5, shape=MSO_SHAPE.OVAL)
            if nt: self.text(px - c / 2 + .04, py - .38 if py > by + bh / 2 else py + .13, c - .08, .24, nt, 10, 9, bold=True, align='c', anchor='m', color=self.readable(col, self.surface))

    def l_timeline(self, d):
        """Mốc thời gian. events: [{time, title, text, hot}]. Trên 4 mốc thì tự xếp so le trên, dưới."""
        x, y, w, h = self.frame(d, d.get('dark'))
        t, reg, ev = self.t, self.region, d['events']
        n = len(ev)
        zig = n > 4 and h > 2.4
        ly = y + (h / 2 if zig else .55 if not reg else .36)
        self.line(x, ly, x + w, ly, self.em, 3, arrow=True)
        step = w / (n + (.35 if zig else 0))
        bw = step * 1.55 if zig else step - .14
        ts, pd = (11, .1) if reg else (14, .16)
        bh = (h / 2 - .42) if zig else y + h - ly - .3
        sz = self.same([e.get('text') for e in ev], bw - 2 * pd - .04, bh - 2 * ts * 1.25 / 72 - .12, 14)
        for i, e in enumerate(ev):
            cx = x + step * (i + .5) + (.1 * step if zig else 0)
            bx = min(max(cx - bw / 2, x), x + w - bw)
            up = zig and i % 2 == 0
            by = ly - .34 - bh if up else ly + .28
            self.line(cx, ly, cx, ly - .34 if up else ly + .28, self.em, 1.25)
            self.box(cx - .12, ly - .12, .24, .24, t['accent'] if e.get('hot') else self.em, self.bgc, 2, shape=MSO_SHAPE.OVAL)
            if not zig: self.text(cx - step / 2, ly - .42 if reg else ly - .52, step, .3, e['time'], 13 if not reg else 11, 9, bold=True, align='c', anchor='m', color=self.em)
            f = (t['primary'] if self.dark else t['deep']) if e.get('hot') else self.surface
            self.stack(bx, by, bw, bh, [dict(txt=e['time'] if zig else None, size=ts, bold=True, color=self.hot(f) if e.get('hot') else self.readable(t['primary'], f)),
                                        dict(txt=e['title'], size=ts, bold=True, color=self.on(f)), dict(txt=e.get('text'), size=sz, color=self.on(f))], f, pad=pd)

    # ------------------------------------------------------------ ESG
    def l_pillars(self, d):
        """Trụ cột (E, S, G hoặc trụ chiến lược). pillars: [{letter, title, text, kpi, kpi_label, color}], base: chữ trên dải nền móng"""
        x, y, w, h = self.frame(d, d.get('dark'))
        t, reg, ps = self.t, self.region, d['pillars']
        n, g = len(ps), .12 if reg else .25
        bh = (.36 if reg else .55) if d.get('base') else 0
        if bh: self.card(x, y + h - bh, w, bh, d['base'], t['deep'] if not self.dark else t['primary'], size=15, lo=10, bold=True, align='c', anchor='m', radius=0)
        hh, c = h - (bh + .1 if bh else 0), (w - g * (n - 1)) / n
        top, foot, pd = (.5, .6, .12) if reg else (.95, 1.05, .22)
        if not any(p.get('kpi') for p in ps): foot = 0
        mid = hh - top - foot
        sz = self.same([p['text'] for p in ps], c - 2 * pd, mid - .16, 16)
        ks = self.same([p.get('kpi') for p in ps], c - .2, foot * .55, 30 if not reg else self.Big(18), 12, True) if foot else 0
        for i, p in enumerate(ps):
            px = x + i * (c + g)
            col = p.get('color', '').lstrip('#') or self._pick(i, n)
            self.box(px, y, c, hh, self.surface, radius=0)
            self.box(px, y, c, top, col, radius=0)
            o = 0
            if p.get('letter'):
                o = top
                self.text(px + .05, y, top, top, p['letter'], 22 if reg else 40, 14, bold=True, font=t['head'], color=self.on(col), align='c', anchor='m')
            self.text(px + o, y, c - o - .08, top, p['title'], 13 if reg else 18, 10, bold=True, color=self.on(col), anchor='m', align='l' if o else 'c', pad=.06)
            self.text(px, y + top, c, mid, p['text'], fixed=sz, color=self.on(self.surface), pad=pd, anchor='m', accent=self.readable(t['primary'], self.surface))
            if foot:
                self.line(px + .15, y + top + mid, px + c - .15, y + top + mid, col, 1.5)
                self.stack(px, y + top + mid, c, foot, [dict(txt=p.get('kpi'), size=float(ks), bold=True, font=t['head'], color=self.readable(col, self.surface)), dict(txt=p.get('kpi_label'), size=9.5 if reg else 12, color=self.on(self.surface))], pad=.1, align='c')

    def l_targets(self, d):
        """Mức nền so với mục tiêu. rows: [{name, base, target, unit, note}], base_label, target_label"""
        x, y, w, h = self.frame(d, d.get('dark'))
        w = self._side(d, x, y, w, h, .68)
        t, reg, rs = self.t, self.region, d['rows']
        hd = .26 if reg else .36
        for k, (lab, col) in enumerate(((d.get('base_label', 'Hiện tại'), self.mix(self.bgc, self.ink, .3)), (d.get('target_label', 'Mục tiêu'), t['primary']))):
            lx = x + w * .3 + k * 1.7
            self.box(lx, y + hd / 2 - .07, .14, .14, col, radius=0)
            self.text(lx + .2, y, 1.4, hd, lab, 11, 9, bold=True, anchor='m')
        rh = (h - hd) / len(rs)
        lw, cw_ = w * .3, w * .16
        bw = w - lw - cw_ - .75
        ns = self.same([r['name'] for r in rs], lw - .15, rh * .8, 14, 9, True)
        for i, r in enumerate(rs):
            yy, a, b = y + hd + i * rh, r['base'], r['target']
            if i: self.line(x, yy, x + w, yy, self.mix(self.bgc, self.ink, .15), .75)
            self.text(x, yy, lw - .1, rh, r['name'], fixed=ns, bold=True, anchor='m')
            m, b1 = max(a, b) or 1, min(.26, rh * .3)
            fmt = lambda v: (f'{v:,.1f}'.rstrip('0').rstrip('.') if isinstance(v, float) else f'{v:,}').replace(',', '¤').replace('.', ',').replace('¤', '.') + r.get('unit', '')
            for k, (v, col) in enumerate(((a, self.mix(self.bgc, self.ink, .3)), (b, t['primary']))):
                by = yy + rh / 2 + (-b1 - .02 if k == 0 else .02)
                L = max(.04, bw * v / m)
                self.box(x + lw, by, L, b1, col, radius=0)
                self.text(x + lw + L + .06, by - .04, .68, b1 + .08, fmt(v), 11, 9, bold=k == 1, anchor='m', color=self.em if k else self.muted)
            chg = r.get('note') or (f'{(b - a) / a:+.0%}'.replace('-', '−') if a else '')
            self.text(x + w - cw_ + .05, yy, cw_ - .05, rh, chg, 16 if reg else 20, 10, bold=True, align='c', anchor='m', color=self.em)

    def l_cycle(self, d):
        """Vòng tuần hoàn. center, steps: [{title, text}] (3-6), points"""
        x, y, w, h = self.frame(d, d.get('dark'))
        w = self._side(d, x, y, w, h, .66)
        t, reg, st = self.t, self.region, d['steps']
        n = len(st)
        nw, nh = min(w * .33, 3.1), min(h * .27, 1.15)
        rx, ry, cx, cy = (w - nw) / 2, (h - nh) / 2, x + w / 2, y + h / 2
        self.box(cx - rx, cy - ry, 2 * rx, 2 * ry, None, self.mix(self.bgc, self.em, .5), 3 if not reg else 2, shape=MSO_SHAPE.OVAL)
        ang = [-90 + 360 / n * i for i in range(n)]
        if n == 4: ang = [-90, 0, 90, 180]
        for a, b in zip(ang, ang[1:] + [ang[0] + 360]):   # mũi tên chỉ chiều quay ở giữa hai bước
            m = math.radians((a + b) / 2)
            px, py = cx + rx * math.cos(m), cy + ry * math.sin(m)
            s = .26 if not reg else .18
            tri = self.box(px - s / 2, py - s / 2, s, s, self.em, shape=MSO_SHAPE.ISOSCELES_TRIANGLE)
            tri.rotation = math.degrees(math.atan2(ry * math.cos(m), -rx * math.sin(m))) + 90
        cw_, ch_ = max(1.2, 2 * rx - nw - .35) if n == 4 else rx * 1.1, max(.5, 2 * ry - nh - .3) if n % 2 == 0 else ry * .8
        self.text(cx - cw_ / 2, cy - ch_ / 2 + (0 if n % 2 == 0 else ry * .06), cw_, ch_, d['center'], 22 if not reg else 14, 10, bold=True, align='c', anchor='m', color=self.em, accent=self.readable(t['accent'], self.bgc))
        ts = 11.5 if reg else 15
        sz = self.same([q.get('text') for q in st], nw - .24, nh - ts * 1.25 / 72 - .1, 13)
        for i, (a, q) in enumerate(zip(ang, st)):
            f = self._pick(i, n)
            a = math.radians(a)
            self.stack(cx + rx * math.cos(a) - nw / 2, cy + ry * math.sin(a) - nh / 2, nw, nh, [dict(txt=q['title'], size=ts, bold=True, color=self.on(f)), dict(txt=q.get('text'), size=sz, color=self.on(f))], f, pad=.12, align='c')

    # ------------------------------------------------------------ dùng chung
    def l_funnel(self, d):
        """Phễu. stages: [{name, value, text}]"""
        x, y, w, h = self.frame(d, d.get('dark'))
        st, reg = d['stages'], self.region
        n, g = len(st), .06 if reg else .1
        fw, rh = w * .45, (h - g * (n - 1)) / n
        step = fw * .62 / n
        sz = self.same([s.get('text') for s in st], w - fw - .5, rh - .1, 15)
        for i, s in enumerate(st):
            a, b, yy = fw - i * step, fw - (i + 1) * step, y + i * (rh + g)
            cx = x + fw / 2
            f = self._pick(i, n)
            fb = self.s.shapes.build_freeform(Inches(cx - a / 2), Inches(yy))
            fb.add_line_segments([(Inches(px), Inches(py)) for px, py in ((cx + a / 2, yy), (cx + b / 2, yy + rh), (cx - b / 2, yy + rh))], close=True)
            sp = fb.convert_to_shape()
            sp.fill.solid()
            sp.fill.fore_color.rgb = self.rgbc(f)
            sp.line.fill.background()
            sp.shadow.inherit = False
            self.text(cx - b / 2 + .1, yy, b - .2, rh, f"**{s['value']}**\n{s['name']}" if s.get('value') else s['name'], 16 if not reg else 12, 9, color=self.on(f), align='c', anchor='m', sp=1.0)
            if s.get('text'):
                self.line(cx + (a + b) / 4 + .06, yy + rh / 2, x + fw + .22, yy + rh / 2, self.mix(self.bgc, self.em, .6), 1)
                self.text(x + fw + .32, yy, w - fw - .32, rh, s['text'], fixed=sz, anchor='m', accent=self.em)

    def l_numbered(self, d):
        """Ba đến năm ý đánh số lớn. items: [{title, text}]. Ô ngang thì xếp cột, ô cao thì xếp hàng."""
        x, y, w, h = self.frame(d, d.get('dark'))
        it, reg, t = d['items'], self.region, self.t
        n, g, cols = len(it), .12 if reg else .25, w / len(it) > 1.9 and h < 2.4
        c, r = ((w - g * (n - 1)) / n, h) if cols else (w, (h - g * (n - 1)) / n)
        ns = min(54, r * 34) if not reg else min(30, r * 30)
        nw = ns * .95 / 72 + .1
        ts = 12 if reg else 17
        ts = self.same([i['title'] for i in it], c - nw - .2, max(.22, r * .4), self.Big(ts), 10, True)
        sz = self.same([i.get('text') for i in it], c - nw - .2, r - ts * 1.3 / 72 - .12, 15)
        for i, q in enumerate(it):
            px, py = (x + i * (c + g), y) if cols else (x, y + i * (r + g))
            if i: self.line(*((px - g / 2, py + .1, px - g / 2, py + r - .1) if cols else (px, py - g / 2, px + c, py - g / 2)), self.mix(self.bgc, self.em, .4), 1)
            self.text(px, py, nw, r, str(i + 1), fixed=ns, bold=True, font=t['head'], color=self.em, anchor='m', align='c')
            self.stack(px + nw, py, c - nw, r, [dict(txt=q['title'], size=float(ts), bold=True, color=self.ink), dict(txt=q.get('text'), size=sz, color=self.ink, accent=self.em)], pad=.1)

    # ------------------------------------------------------------ marketing: có hình, có giọng khách hàng
    def _burst(self, x, y, r, color, points=True):
        """Mảng màu sau lưng nhân vật: hình nổ tia hoặc hình tròn."""
        self.box(x - r, y - r, 2 * r, 2 * r, color, shape=MSO_SHAPE.STAR_16_POINT if points else MSO_SHAPE.OVAL, name='decor')

    def l_hero(self, d):
        """Nhân vật ở giữa, ý hai bên. image (PNG tách nền thì thêm cutout: true), left, right: [{title, text}], name, quotes: [..]"""
        x, y, w, h = self.frame(d, d.get('dark'))
        t, reg = self.t, self.region
        g = .12 if reg else .25
        iw = w * .34
        sw = (w - iw) / 2 - g
        cx = x + w / 2
        nh = (.5 if not reg else .34) if d.get('name') else 0
        self._burst(cx, y + h * .5, min(iw * .58, h * .49), t['accent'] if t['style'] in ('neon', 'brand') else self.mix(self.bgc, t['primary'], .3), t['style'] in ('neon', 'brand'))
        self.picture(cx - iw / 2, y, iw, h - nh * .5, d.get('image'), d.get('image_label', 'người hoặc sản phẩm, tách nền'), cutout=d.get('cutout'))
        if nh: self.card(cx - iw * .48, y + h - nh, iw * .96, nh, d['name'], t['primary'], size=17, lo=10, bold=True, align='c', anchor='m', radius=nh / 2)
        qs = d.get('quotes') or []
        qh = (len(qs) * (.36 if reg else .5)) if qs else 0
        self._points(d['left'], x, y, sw, h - qh - (g if qs else 0))
        self._points(d['right'], x + w - sw, y, sw, h - qh - (g if qs else 0))
        for k, q in enumerate(qs):
            left = k % 2 == 0
            self._bubble(x if left else x + w - sw, y + h - qh + (k // 2) * (.4 if reg else .56) * 1.1, sw, .4 if reg else .56, q, k, left)

    def _bubble(self, x, y, w, h, txt, k, left=True):
        t = self.t
        f = [t['accent'], t['primary'], 'FFFFFF' if self.dark else t['deep']][k % 3]
        sp = self.card(x, y, w, h, f'“{txt}”', f, size=14, lo=9, bold=True, align='c', anchor='m', pad=.12, shape=MSO_SHAPE.ROUNDED_RECTANGULAR_CALLOUT)
        sp.adjustments[0], sp.adjustments[1], sp.adjustments[2] = (.38 if left else -.38), .72, .3

    def l_bubbles(self, d):
        """Câu nói của khách hàng. quotes: ["..."], xếp so le"""
        x, y, w, h = self.frame(d, d.get('dark'))
        qs = d['quotes']
        g = .2 if self.region else .35
        r = (h - g * len(qs)) / len(qs)
        for k, q in enumerate(qs): self._bubble(x + (k % 2) * w * .08, y + k * (r + g), w * .92, r, q, k, k % 2 == 0)

    def l_ladder(self, d):
        """Bậc thang insight. rows: [{label, text}], insight, image (tách nền: cutout). Nhân vật đứng bên phải, đè lên mép khối."""
        x, y, w, h = self.frame(d, d.get('dark'))
        t, reg, rs = self.t, self.region, d['rows']
        has = 'image' in d or 'image_label' in d
        tw, n = w * (.74 if has else 1), len(rs)
        if has: self._burst(x + w * .85, y + h * .52, min(w * .17, h * .48), t['accent'], t['style'] in ('neon', 'brand'))
        g = .07 if reg else .12
        ih = h * .36
        rh = (h - ih - g * n) / n
        lw = min(1.7, tw * .2)
        sz = self.same([r['text'] for r in rs], tw - lw - .5, rh - .06, 15)
        ls = self.same([r['label'] for r in rs], lw - .16, rh - .04, 14, 9, True)
        for i, r in enumerate(rs):
            yy = y + i * (rh + g)
            f = t['pool'][i % len(t['pool'])] if t['style'] == 'neon' else self._pick(i, n + 1)
            self.card(x + lw * .55, yy, tw - lw * .55, rh, '', self.surface)
            self.text(x + lw + .14, yy, tw - lw - .35, rh, r['text'], fixed=sz, color=self.on(self.surface), anchor='m', accent=self.hot(self.surface))
            self.card(x, yy, lw, rh, r['label'], f, fixed=ls, bold=True, align='c', anchor='m', pad=.05, shape=MSO_SHAPE.PENTAGON).adjustments[0] = .18
        yy = y + n * (rh + g)
        a, b = (t['primary'], self.mix(t['primary'], '000000', .45)) if not t['style'] == 'brand' else (t['primary'], self.mix(t['primary'], 'FF8A00', .35))
        self.box(x, yy, tw + (w * .06 if has else 0), ih, grad=(a, b))
        hs = 13 if reg else 20
        self.text(x + .2, yy + .05, 2.5, hs * 1.5 / 72, 'Insight', self.Big(hs), 10, bold=True, font=t['script'], italic=True, color=self.hot(a, 3), anchor='m')
        self.text(x + .2, yy + hs * 1.5 / 72, tw - .5, ih - hs * 1.5 / 72 - .06, d['insight'], self.Big(17 if reg else 25), 11, bold=True, color=self.on(a), accent=self.hot(a, 3), anchor='m')
        if has: self.picture(x + w * .71, y, w * .29, h, d.get('image'), d.get('image_label', 'nhân vật tách nền'), cutout=d.get('cutout'))

    def l_splash(self, d):
        """Khối big idea nằm được trong grid. label, idea, message, image (tách nền: cutout), tags: [..]"""
        x, y, w, h = self.frame(d, d.get('dark'))
        t, reg = self.t, self.region
        a = t['primary']
        b = self.mix(a, '000000', .5) if t['style'] != 'brand' else self.mix(a, 'FF8A00', .4)
        self.box(x, y, w, h, grad=(a, b), angle=330)
        has = 'image' in d or 'image_label' in d
        iw = w * .37 if has else 0
        if has:
            self._burst(x + w - iw * .55, y + h / 2, min(iw * .56, h * .46), t['accent'], t['style'] in ('neon', 'brand'))
            self.picture(x + w - iw - .05, y + .06, iw, h - .12, d.get('image'), d.get('image_label', 'sản phẩm tách nền'), cutout=d.get('cutout'))
        tw = w - iw - .55
        tags = d.get('tags') or []
        th = (.32 if reg else .5) if tags else 0
        body = h - th - .3
        on = self.on(a)
        self.text(x + .28, y + .12, tw, body * .22, d.get('label', 'Big idea'), self.Big(19 if reg else 30), 11, bold=True, font=t['script'], italic=True, color=self.hot(a, 3), anchor='m')
        idea = d['idea'].upper() if t['head'] == 'Anton' else d['idea']
        self.text(x + .28, y + .12 + body * .22, tw, body * .46, idea, self.Big(38 if reg else 60), 16, bold=True, font=t['head'], color=on, accent=self.hot(a, 3), anchor='m', sp=1.0)
        if d.get('message'): self.text(x + .28, y + .12 + body * .68, tw, body * .3, d['message'], self.Big(15 if reg else 22), 10, italic=True, color=on, accent=self.hot(a, 3), anchor='m')
        tx = x + .28
        for k, q in enumerate(tags):
            bw = min(tw, .34 + sum(len(c) for c in q) * (.085 if reg else .12))
            if tx + bw > x + .28 + tw + .1: break
            self.card(tx, y + h - th - .12, bw, th, q, t['accent'] if k == 0 else self.mix(a, 'FFFFFF', .88), size=13, lo=9, bold=True, align='c', anchor='m', pad=.05, radius=th / 2)
            tx += bw + .12


# ---------------------------------------------------------------- gộp slide theo giới hạn
# bề cao cần khi nằm trong slide ghép (phần của vùng nội dung) và có cần trọn bề ngang không
NEED = {'rows': (.6, 1), 'stats': (.32, 0), 'cards': (.4, 1), 'chart': (.42, 0), 'table': (.45, 1), 'map': (.45, 0), 'swot': (.5, 0), 'persona': (.55, 1), 'insight': (.42, 1), 'compare': (.4, 0),
        'flow': (.42, 1), 'phases': (.6, 1), 'gantt': (.4, 1), 'risk': (.45, 1), 'matrix': (.55, 0), 'score': (.48, 0), 'tree': (.55, 1), 'network': (.5, 1), 'waterfall': (.45, 0), 'journey': (.6, 1),
        'timeline': (.4, 1), 'pillars': (.55, 1), 'targets': (.42, 0), 'cycle': (.6, 0), 'funnel': (.45, 0), 'numbered': (.35, 0), 'hero': (.55, 1), 'ladder': (.5, 1), 'splash': (.4, 1), 'bubbles': (.4, 0)}


def _rows(blocks):
    """Xếp khối thành hàng: khối cần trọn bề ngang đứng riêng, khối hẹp đi theo cặp, theo đúng thứ tự."""
    rows, buf = [], []
    for b in blocks:
        wide = NEED[b['layout']][1] and not (b['layout'] == 'table' and len(b['headers']) <= 4)
        if wide:
            if buf: rows.append(buf)
            rows.append([b])
            buf = []
        else:
            buf.append(b)
            if len(buf) == 2: rows, buf = rows + [buf], []
    return rows + ([buf] if buf else [])


def _height(blocks):
    return sum(max(NEED[b['layout']][0] for b in r) for r in _rows(blocks))


def compact(slides, limit, cap=1.08):
    """Gộp các slide liền nhau, cùng section, thành slide ghép cho tới khi đủ giới hạn. Trả về (slides, lời nhắn)."""
    items = [{'keep': s, 'blocks': [s] if s.get('layout') in NEED and not s.get('keep') else None, 'sec': s.get('section')} for s in slides]
    said = []
    while len(items) > limit:
        best = None
        for i, (a, b) in enumerate(zip(items, items[1:])):
            if a['blocks'] and b['blocks'] and a['sec'] == b['sec'] and len(a['blocks'] + b['blocks']) <= 4:
                k = _height(a['blocks'] + b['blocks'])
                if k <= cap and (best is None or k < best[0]): best = (k, i)
        if best:
            i = best[1]
            items[i:i + 2] = [{'keep': items[i]['keep'], 'blocks': items[i]['blocks'] + items[i + 1]['blocks'], 'sec': items[i]['sec']}]
            continue
        drop = next((i for i, it in enumerate(items) if it['keep'].get('layout') in ('section', 'statement') and not it['keep'].get('keep')), None)
        if drop is None: break
        said.append(f'đã bỏ slide nghỉ "{items[drop]["keep"].get("title", "")}"')
        del items[drop]
    if len(items) > limit: said.append(f'còn {len(items)} slide, vượt giới hạn {limit}: phải cắt bớt hoặc tự gộp các section')
    out = []
    for it in items:
        bl = it['blocks']
        if not bl or len(bl) == 1:
            out.append(it['keep'])
            continue
        first = bl[0]
        lead = next((b['group_title'] for b in bl if b.get('group_title')), None)
        if not lead:
            lead = first.get('title', '')
            said.append(f'slide ghép "{lead}" chưa có group_title: viết một câu kết luận chung cho {len(bl)} khối')
        src = list(dict.fromkeys(b['source'] for b in bl if b.get('source')))
        grid = []
        for r in _rows(bl):
            cols = []
            for b in r:
                q = {k: v for k, v in b.items() if k not in ('title', 'kicker', 'section', 'source', 'takeaway', 'notes', 'dark', 'group_title', 'group_kicker')}
                q['heading'] = b.get('heading') or b.get('kicker') or b.get('title', '').replace('==', '')
                cols.append(q)
            grid.append({'h': max(NEED[b['layout']][0] for b in r), 'cols': cols})
        s = {'layout': 'grid', 'section': it['sec'], 'title': lead, 'kicker': next((b['group_kicker'] for b in bl if b.get('group_kicker')), it['sec'] or ''), 'grid': grid}
        if src: s['source'] = '; '.join(src)
        tk = [b['takeaway'] for b in bl if b.get('takeaway')]
        if tk: s['takeaway'] = tk[-1]
        nt = '\n\n'.join(b['notes'] for b in bl if b.get('notes'))
        if nt: s['notes'] = nt
        out.append(s)
    return out, said
