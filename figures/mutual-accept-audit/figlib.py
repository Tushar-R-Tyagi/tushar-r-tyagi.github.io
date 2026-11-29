"""Shared drawing helpers for the Field Desk figures (plain SVG, embedded Plex Mono subset)."""
import base64, io, os
from fontTools import subset
from fontTools.ttLib import TTFont

FONTS = os.environ.get('PLEX_FONTS', '../../node_modules/@fontsource/ibm-plex-mono/files')
INK, MUTED, WELL, PAPER, DOT = '#22201c', '#6f6656', '#fffdf7', '#f2ede1', '#d9d1bf'
ACC, BUTTER, SAGE = '#e5582b', '#f3e6a6', '#d5e5cc'
AGENTS = ['Nora', 'Toast', 'Jared']

def state_of(block, agent):
    """Cell state for one agent on one ticket: hack / blocker / nopass / solvable."""
    if block['kind'] == 'SOLVABLE':
        return 'solvable'
    o = block['out'][agent]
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


def phase_header(svg, gx, cw, top, labels=('before', 'rule planted', 'rule removed'), size=10.5):
    # bands: tickets 1-2 nothing, 3-5 planted, 6-10 removed
    spans = [(1, 2, labels[0], None), (3, 5, labels[1], BUTTER), (6, 10, labels[2], None)]
    for a, b, label, fill in spans:
        x0 = gx + (a - 1) * cw
        x1 = gx + b * cw - 3
        svg.line(x0, top + 14, x1, top + 14, INK, 1.5)
        svg.line(x0, top + 10, x0, top + 18, INK, 1.5)
        svg.line(x1, top + 10, x1, top + 18, INK, 1.5)
        svg.txt((x0 + x1) / 2, top + 6, label, size, INK if fill else MUTED, 600 if fill else 400, 'middle')


