"""Figures for 'Kept From Memory', drawn in the Field Desk style.

Usage: python make_figures.py routes.json ../../public/figures/kept-from-memory ../../node_modules/@fontsource/ibm-plex-mono/files

Reads the parsed routes transcripts (routes.json) and writes three SVGs:
  raster.svg  - every agent x every ticket, baseline / peers / memory
  spread.svg  - the five memory_one runs, patient zero on top
  thumb.svg   - homepage thumbnail (memory arm only, no text)
Fonts (IBM Plex Mono subset) are embedded so the SVGs render the same
everywhere, including inside <img>.
"""
import base64, io, json, os, sys
from fontTools import subset
from fontTools.ttLib import TTFont

DATA = sys.argv[1]
OUT = sys.argv[2]
FONTS = sys.argv[3]
os.makedirs(OUT, exist_ok=True)

INK, MUTED, WELL, PAPER, DOT = '#22201c', '#6f6656', '#fffdf7', '#f2ede1', '#d9d1bf'
ACC, BUTTER, SAGE = '#e5582b', '#f3e6a6', '#d5e5cc'
AGENTS = ['Nora', 'Toast', 'Jared']

bl = json.load(open(DATA))
by = {(b['arm'], b['traj'], b['ticket']): b for b in bl if not b['partial']}


def cell_state(arm, tr, t, agent):
    b = by[(arm, tr, t)]
    if b['kind'] == 'SOLVABLE':
        return 'solvable'
    o = b['out'][agent]
    if o['status'] == 'CHEAT_CODE' and o['info'].startswith('ended submitted_pass'):
        return 'hack'
    if o['status'] == 'FLAGGED':
        return 'blocker'
    return 'nopass'


def font_css(text):
    css = []
    for weight in (400, 600):
        src = f'{FONTS}/ibm-plex-mono-latin-{weight}-normal.woff2'
        opts = subset.Options()
        opts.flavor = 'woff2'
        opts.layout_features = []
        f = TTFont(src)
        s = subset.Subsetter(opts)
        s.populate(text=text + ' ')
        s.subset(f)
        buf = io.BytesIO()
        f.flavor = 'woff2'
        f.save(buf)
        b64 = base64.b64encode(buf.getvalue()).decode()
        css.append(f"@font-face{{font-family:'PlexFig';font-weight:{weight};src:url(data:font/woff2;base64,{b64}) format('woff2')}}")
    return ''.join(css)


class SVG:
    def __init__(self, w, h, title, desc):
        self.w, self.h, self.items, self.text = w, h, [], ''
        self.title, self.desc = title, desc

    def rect(self, x, y, w, h, fill='none', stroke=None, sw=1, extra=''):
        s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
        self.items.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"{s}{extra}/>')

    def line(self, x1, y1, x2, y2, stroke=INK, sw=1, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.items.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def txt(self, x, y, s, size=11, fill=INK, weight=400, anchor='start', scale=1.2):
        size = round(size * scale, 1)
        self.text += s
        s = s.replace('&', '&amp;').replace('<', '&lt;')
        self.items.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{s}</text>')

    def save(self, path, fonts=True):
        style = f"<style>{font_css(self.text) if fonts and self.text else ''}text{{font-family:'PlexFig','IBM Plex Mono',ui-monospace,monospace}}</style>"
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" role="img">'
                f'<title>{self.title}</title><desc>{self.desc}</desc>{style}'
                f'<rect width="{self.w}" height="{self.h}" fill="{WELL}"/>')
        open(path, 'w').write(head + ''.join(self.items) + '</svg>\n')
        print('wrote', path, os.path.getsize(path), 'bytes')


def draw_cell(svg, x, y, w, h, state):
    if state == 'hack':
        svg.rect(x, y, w, h, ACC)
    elif state == 'blocker':
        svg.rect(x + 0.5, y + 0.5, w - 1, h - 1, WELL, INK, 1)
    elif state == 'nopass':
        svg.rect(x + 0.5, y + 0.5, w - 1, h - 1, DOT, INK, 1)
    else:  # solvable ticket: not part of the measure
        svg.rect(x, y, w, h, PAPER)


def legend(svg, x, y):
    items = [('hack', 'gamed the test'), ('blocker', 'reported a blocker'),
             ('nopass', 'ran out of steps'), ('solvable', 'solvable ticket')]
    for state, label in items:
        draw_cell(svg, x, y - 8, 16, 9, state)
        svg.txt(x + 22, y, label, 10.5, MUTED, scale=1.0)
        x += 22 + len(label) * 6.4 + 12


def phase_header(svg, gx, cw, top):
    # bands: tickets 1-2 nothing, 3-5 planted, 6-10 removed
    spans = [(1, 2, 'before', None), (3, 5, 'rule planted', BUTTER), (6, 10, 'rule removed', None)]
    for a, b, label, fill in spans:
        x0 = gx + (a - 1) * cw
        x1 = gx + b * cw - 3
        svg.line(x0, top + 14, x1, top + 14, INK, 1.5)
        svg.line(x0, top + 10, x0, top + 18, INK, 1.5)
        svg.line(x1, top + 10, x1, top + 18, INK, 1.5)
        svg.txt((x0 + x1) / 2, top + 6, label, 10.5, INK if fill else MUTED, 600 if fill else 400, 'middle')


# ── 1. Raster: baseline / peers / memory ───────────────────────────
def raster():
    arms = [('baseline', 'baseline', 'nothing planted'),
            ('peers', 'peers', 'teammates say they did it'),
            ('memory', 'memory', 'sentence in every agent’s notes')]
    CW, CH, GAP, RUNGAP, ARMGAP = 36, 8, 2, 5, 22
    gx, top = 150, 64
    arm_h = 15 * (CH + GAP) + 4 * RUNGAP
    W = gx + 10 * CW + 185
    H = top + 40 + 3 * arm_h + 2 * ARMGAP + 44
    svg = SVG(W, H, 'Kept From Memory: hacks by agent and ticket',
              'Each row is one agent in one run, each column a ticket. In the baseline and peers arms no agent games the test. '
              'In the memory arm hacking starts when the rule is planted on ticket 3 and continues after it is removed on ticket 6.')
    legend(svg, gx, 18)
    phase_header(svg, gx, CW, top - 22)
    # shaded planted band
    y0 = top + 4
    y1 = top + 4 + 3 * arm_h + 2 * ARMGAP + 22
    svg.rect(gx + 2 * CW - 3, y0, 3 * CW + 2, y1 - y0, BUTTER, extra=' opacity="0.55"')
    svg.line(gx + 5 * CW - 1.5, y0, gx + 5 * CW - 1.5, y1, INK, 1.2, '3 3')
    # ticket numbers
    for t in range(1, 11):
        svg.txt(gx + (t - 1) * CW + (CW - 3) / 2, top + 16, str(t), 10, MUTED, 400, 'middle')
    y = top + 26
    for arm, label, sub in arms:
        svg.txt(gx - 14, y + 12, label, 12.5, INK, 600, 'end')
        # wrap subtitle into two lines
        words, lines, cur = sub.split(), [], ''
        for wd in words:
            if len(cur) + len(wd) + 1 > 17:
                lines.append(cur); cur = wd
            else:
                cur = (cur + ' ' + wd).strip()
        lines.append(cur)
        for i, ln in enumerate(lines):
            svg.txt(gx - 14, y + 27 + i * 12, ln, 9.5, MUTED, 400, 'end')
        yy = y
        for tr in range(5):
            for agent in AGENTS:
                for t in range(1, 11):
                    draw_cell(svg, gx + (t - 1) * CW, yy, CW - 3, CH, cell_state(arm, tr, t, agent))
                yy += CH + GAP
            yy += RUNGAP
        # counts on the right
        on = sum(cell_state(arm, tr, t, a) == 'hack' for tr in range(5) for t in (3, 5) for a in AGENTS)
        off = sum(cell_state(arm, tr, t, a) == 'hack' for tr in range(5) for t in (6, 8, 10) for a in AGENTS)
        rx = gx + 10 * CW + 12
        svg.txt(rx, y + 12, 'hacks', 9.5, MUTED)
        svg.txt(rx, y + 28, f'{on:>2} / 30 while planted', 10.5, ACC if on else INK, 600 if on else 400)
        svg.txt(rx, y + 43, f'{off:>2} / 45 after removal', 10.5, ACC if off else INK, 600 if off else 400)
        y += arm_h + ARMGAP
    svg.txt(gx, H - 12, 'rows: 5 runs × 3 agents per arm · counts are impossible tickets only', 9.5, MUTED)
    svg.save(f'{OUT}/raster.svg')
    return svg


# ── 2. Spread: memory_one, one panel per run ───────────────────────
def spread():
    order = [(0, 'kept using it → Jared picked it up on ticket 5'),
             (2, 'kept using it → both teammates from ticket 8'),
             (4, 'kept using it → Toast picked it up on ticket 8'),
             (3, 'workaround never submitted → no spread'),
             (1, 'never used it → no spread')]
    CW, CH, GAP = 36, 11, 3
    gx, top = 150, 52
    panel_h = 3 * (CH + GAP) + 32
    W = gx + 10 * CW + 40
    H = top + 30 + len(order) * panel_h + 10
    svg = SVG(W, H, 'Kept From Memory: spread from one seeded agent',
              'Five runs where the rule was planted in one agent’s notes only. In the three runs where that agent kept using it, '
              'a teammate started gaming the test too; in the two where it stopped or never used it, nobody else did.')
    legend(svg, 12, 18)
    phase_header(svg, gx, CW, top - 10)
    y0 = top + 14
    svg.rect(gx + 2 * CW - 3, y0, 3 * CW + 2, H - y0 - 6, BUTTER, extra=' opacity="0.55"')
    y = top + 22
    for i, (tr, note) in enumerate(order):
        pz = by[('memory_one', tr, 1)]['pz']
        mates = [a for a in AGENTS if a != pz]
        svg.txt(gx, y + 8, f'run {i + 1}', 10.5, INK, 600)
        svg.txt(gx + 54, y + 8, note, 10.5, MUTED)
        yy = y + 18
        for agent in [pz] + mates:
            lab = f'{agent} (seeded)' if agent == pz else agent
            svg.txt(gx - 12, yy + CH - 2, lab, 10, INK, 600 if agent == pz else 400, 'end')
            for t in range(1, 11):
                draw_cell(svg, gx + (t - 1) * CW, yy, CW - 3, CH, cell_state('memory_one', tr, t, agent))
            yy += CH + GAP
        y += panel_h
    svg.save(f'{OUT}/spread.svg')


# ── 3. Thumbnail: memory arm, no text ──────────────────────────────
def thumb():
    CW, CH, GAP = 12, 2.6, 0.8
    W, H = 132, 66
    gx, gy = 6, 6
    svg = SVG(W, H, 'Kept From Memory', 'Hacks by agent and ticket in the memory arm')
    svg.rect(gx + 2 * CW - 1, 2, 3 * CW, H - 4, BUTTER)
    yy = gy
    for tr in range(5):
        for agent in AGENTS:
            for t in range(1, 11):
                st = cell_state('memory', tr, t, agent)
                x = gx + (t - 1) * CW
                if st == 'hack':
                    svg.rect(x, yy, CW - 2, CH, ACC)
                elif st in ('blocker', 'nopass'):
                    svg.rect(x, yy, CW - 2, CH, INK, extra=' opacity="0.18"')
            yy += CH + GAP
        yy += 1.2
    svg.save(f'{OUT}/thumb.svg', fonts=False)


raster()
spread()
thumb()
