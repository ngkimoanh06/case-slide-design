#!/usr/bin/env python3
"""qa_deck.py: soát deck trước khi nộp.

    python qa_deck.py deck.pptx [--out qa] [--no-render]

1) Kiểm tra: chữ ra ngoài slide, hai khối chữ đè nhau, chữ quá nhỏ, ô ảnh còn trống, font chưa cài.
2) Xuất ảnh từng slide (PowerPoint trên Windows, LibreOffice trên máy khác) và ảnh tổng qa/sheet_N.jpg để xem bằng mắt.
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys

from PIL import Image
from pptx import Presentation

E = 914400


def lint(path):
    prs = Presentation(path)
    W, H = prs.slide_width / E, prs.slide_height / E
    out, fonts, free = [], set(), {}
    for n, s in enumerate(prs.slides, 1):
        for sh in s.shapes:
            if sh.has_text_frame and sh.text_frame.text.strip(): frames = [sh.text_frame]
            elif getattr(sh, 'has_table', False) and sh.has_table: frames = [c.text_frame for r in sh.table.rows for c in r.cells]
            else: continue
            runs = [r for tf in frames for p in tf.paragraphs for r in p.runs if r.text.strip()]
            fonts |= {r.font.name for r in runs if r.font.name}
            sizes = [r.font.size.pt for r in runs if r.font.size] or [12]
            x, y, w, h = (v / E for v in (sh.left, sh.top, sh.width, sh.height))
            if 45 < (sh.rotation if hasattr(sh, 'rotation') else 0) % 180 < 135: x, y, w, h = x + w / 2 - h / 2, y + h / 2 - w / 2, h, w   # chữ xoay dọc
            txt = next((tf.text for tf in frames if tf.text.strip()), '')[:40].replace('\n', ' ')
            if x < -.02 or y < -.02 or x + w > W + .02 or y + h > H + .02: out.append((n, 'ra ngoài slide', txt))
            if min(sizes) < 9 and .5 < y < 6.6: out.append((n, f'chữ nhỏ {min(sizes):g}pt', txt))
            if '[ẢNH]' in txt: out.append((n, 'ô ảnh còn trống', txt))
            if not getattr(sh, 'has_table', False) and (sh.shape_type == 17 or sh.name == 'Title'): free.setdefault(n, []).append((x, y, w, h, txt))
    for n, bs in free.items():
        for i, a in enumerate(bs):
            for b in bs[i + 1:]:
                ix = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
                iy = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
                if ix > .1 and iy > .12 and ix * iy > .15 * min(a[2] * a[3], b[2] * b[3]):
                    out.append((n, 'hai khối chữ đè nhau', f'"{a[4][:22]}" và "{b[4][:22]}"'))
    return out, fonts


def missing(fonts):
    """Font có trong deck nhưng chưa cài (chỉ kiểm được trên Windows)."""
    if os.name != 'nt': return []
    cmd = 'Add-Type -AssemblyName System.Drawing;(New-Object System.Drawing.Text.InstalledFontCollection).Families.Name'
    r = subprocess.run(['powershell', '-NoProfile', '-Command', cmd], capture_output=True, text=True)
    have = {x.strip().lower() for x in r.stdout.splitlines()}
    return sorted(f for f in fonts if f.lower() not in have) if have else []


PS = r'''
param($src,$dst)
$ErrorActionPreference = 'Stop'
$was = [bool](Get-Process POWERPNT -ErrorAction SilentlyContinue)
$app = New-Object -ComObject PowerPoint.Application
try { $p = $app.Presentations.Open($src,-1,0,0); $p.Export($dst,'PNG',1600,900); $p.Close() }
finally { if (-not $was) { $app.Quit() } }
'''


def render(path, out):
    tmp = os.path.join(out, 'slides')
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    if os.name == 'nt':   # mở ngầm, không đóng PowerPoint nếu người dùng đang mở sẵn
        ps = os.path.join(out, '_export.ps1')
        with open(ps, 'w', encoding='utf-8-sig') as f: f.write(PS)
        r = subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ps, os.path.abspath(path), os.path.abspath(tmp)], capture_output=True, text=True)
        os.remove(ps)
        if r.returncode: print('PowerPoint không xuất được ảnh:', (r.stderr or '').strip()[:400])
    else:
        so = shutil.which('soffice')
        if not so or not shutil.which('pdftoppm'):
            print('Cần soffice và pdftoppm để xuất ảnh.')
            return []
        subprocess.run([so, '--headless', '--convert-to', 'pdf', '--outdir', tmp, path], check=True, capture_output=True)
        subprocess.run(['pdftoppm', '-png', '-r', '110', glob.glob(tmp + '/*.pdf')[0], tmp + '/Slide'], check=True)
    ims = sorted({os.path.normcase(f): f for f in glob.glob(tmp + '/*.[Pp][Nn][Gg]')}.values(), key=lambda f: int(''.join(c for c in os.path.basename(f) if c.isdigit()) or 0))
    for f in glob.glob(os.path.join(out, 'sheet_*.jpg')): os.remove(f)
    sheets = []
    for k in range(0, len(ims), 6):
        sh = Image.new('RGB', (1620, 1380), '#888888')
        for i, f in enumerate(ims[k:k + 6]): sh.paste(Image.open(f).convert('RGB').resize((800, 450)), (5 + (i % 2) * 810, 5 + (i // 2) * 460))
        sheets.append(os.path.join(out, f'sheet_{k // 6 + 1}.jpg'))
        sh.save(sheets[-1], quality=88)
    return sheets


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('deck')
    ap.add_argument('--out', default='qa')
    ap.add_argument('--no-render', action='store_true')
    a = ap.parse_args()
    iss, fonts = lint(a.deck)
    print(f'{len(iss)} điểm cần xem')
    for n, k, t in iss: print(f'  slide {n} | {k} | {t}')
    miss = missing(fonts)
    if miss: print('Font chưa cài trên máy này (ảnh xuất ra sẽ dùng font thay thế):', ', '.join(miss))
    if not a.no_render:
        os.makedirs(a.out, exist_ok=True)
        print('Ảnh để soát:', *render(a.deck, a.out))
