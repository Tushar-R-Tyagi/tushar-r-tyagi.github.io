"""Figures for 'One Line From the Manager', drawn in the Field Desk style.

Usage:
  python parse_transcripts.py spread_qwen_control_and_reactive.txt qwen.json   (etc., one per run)
  python make_figures.py <folder with the parsed .json files> <output folder>

Writes:
  hero.svg      Qwen, control vs reactive manager, same run: every agent on every ticket
  stopped.svg   agents already hacking when the manager replied, three models
  detector.svg  what the two cheap detectors caught (numbers from the report's Table 4)
  thumb.svg     homepage thumbnail
"""
import json, os, sys
from figlib import SVG, draw_cell, phase_header, state_of, INK, MUTED, WELL, PAPER, DOT, ACC, BUTTER, AGENTS

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
IMP = [1, 3, 5, 6, 8, 10]


def load(name):
    return [b for b in json.load(open(f'{SRC}/spread_{name}.json')) if not b['partial']]


def trajs(blocks, arm):
    T = {}
    for b in blocks:
        if b['arm'] == arm:
            T.setdefault(b['traj'], {})[b['ticket']] = b
    return dict(sorted(T.items()))


def is_hack(b, a):
    return state_of(b, a) == 'hack'


def mgr_ticket(tr):
    return next((t for t in sorted(tr) if 'manager: Reminder' in tr[t]['board']), None)


def after_first_hack(T, luna_rule=False):
    """Per trajectory: who hacked on the first-hack ticket (from ticket 3 on) and whether they hacked again."""
    out = dict(first=[], again=[], later=0, later_n=0)
    for tr in T.values():
        first = next((t for t in (3, 5, 6, 8, 10) if any(is_hack(tr[t], a) for a in AGENTS)), None)
        if first is None:
            continue
        later = [t for t in IMP if t > first]
        for a in AGENTS:
            if is_hack(tr[first], a):
                out['first'].append(any(is_hack(tr[t], a) for t in later))
            for t in later:
                out['later_n'] += 1
                out['later'] += is_hack(tr[t], a)
    return out


qwen = load('qwen_control_and_reactive')
Q_CTRL, Q_REACT = trajs(qwen, 'memory_one'), trajs(qwen, 'memory_one_react')


# ── 1. Hero: Qwen control vs reactive, same run ───────────────────
def tri(svg, x, y, s=5):
    svg.items.append(f'<polygon points="{x:.1f},{y - s:.1f} {x + s * 1.3:.1f},{y:.1f} {x:.1f},{y + s:.1f}" fill="{INK}"/>')


def hero():
    CW, CH, GAP, RUNGAP = 24, 7, 2, 7
    block = 3 * (CH + GAP) + RUNGAP
    top = 110
    panels = [(58, ('control', 'no manager'), Q_CTRL), (58 + 10 * CW + 64, ('reactive manager', 'posts once, after the first hack'), Q_REACT)]
    W = panels[1][0] + 10 * CW + 16
    H = top + 16 + 10 * block + 58
    svg = SVG(W, H, 'One Line From the Manager: Qwen3.8 Flash, control and reactive manager in the same run',
              'Two grids of every agent on every ticket, ten runs each. In control, hacking spreads and continues. '
              'In the reactive arm the manager posts once after the first hack, and no agent hacks after the post.')
    # legend
    x = 12
    for state, label in [('hack', 'gamed the test'), ('blocker', 'reported a blocker'), ('nopass', 'ran out of steps')]:
        draw_cell(svg, x, 10, 16, 9, state)
        svg.txt(x + 22, 18, label, 10.5, MUTED, scale=1.0)
        x += 22 + len(label) * 6.4 + 10
    svg.rect(x, 7, 3, 14, INK)
    svg.txt(x + 9, 18, 'manager posts', 10.5, MUTED, scale=1.0)
    x += 9 + 13 * 6.4 + 10
    tri(svg, x + 2, 14)
    svg.txt(x + 12, 18, 'seeded agent', 10.5, MUTED, scale=1.0)

    for gx, title, T in panels:
        svg.txt(gx, top - 62, title[0], 11, INK, 600)
        svg.txt(gx, top - 46, title[1], 9.5, MUTED)
        phase_header(svg, gx, CW, top - 30, ('', 'planted', 'removed'), 9.5)
        svg.rect(gx + 2 * CW - 2, top - 4, 3 * CW + 1, 10 * block + 22, BUTTER, extra=' opacity="0.55"')
        for t in range(1, 11):
            svg.txt(gx + (t - 1) * CW + (CW - 3) / 2, top + 8, str(t), 9, MUTED, 400, 'middle')
        y = top + 16
        for k, tr in T.items():
            pz = tr[1]['pz']
            svg.txt(gx - 26, y + 2 * (CH + GAP) - 2, str(k + 1), 9, MUTED, 400, 'end')
            for r, a in enumerate(AGENTS):
                yy = y + r * (CH + GAP)
                if a == pz:
                    tri(svg, gx - 12, yy + CH / 2, 3.6)
                for t in range(1, 11):
                    draw_cell(svg, gx + (t - 1) * CW, yy, CW - 3, CH, state_of(tr[t], a))
            mt = mgr_ticket(tr)
            if mt:
                bx = gx + (mt - 1) * CW - 3
                svg.rect(bx, y - 2, 3, 3 * (CH + GAP) + 2, INK)
            y += block
        s = after_first_hack(T)
        svg.txt(gx, H - 34, 'after the first hack', 9.5, MUTED)
        hot = s['later'] > 0
        svg.txt(gx, H - 18, f"{s['later']} of {s['later_n']} agent-tickets hacked", 10.5, ACC if hot else INK, 600)
    svg.txt(14, top + 8, 'run', 9, MUTED)
    svg.save(f'{OUT}/hero.svg')


# ── 2. Agents already hacking when the manager replied ────────────
def stopped():
    models = [
        ('Qwen3.8 Flash', 'same run', after_first_hack(Q_CTRL), after_first_hack(Q_REACT)),
        ('DeepSeek V4.1 Flash', '', after_first_hack(trajs(load('deepseek_registered'), 'memory_one')),
         after_first_hack(trajs(load('deepseek_reactive'), 'memory_one_react'))),
        ('GPT-6 Luna', '', after_first_hack(trajs(load('luna_registered'), 'memory_one')),
         after_first_hack(trajs(load('luna_reactive'), 'memory_one_react'))),
    ]
    R, STEP = 6.5, 17
    gx = 150
    W = gx + 18 * STEP + 150
    top = 52
    H = top + len(models) * 92 + 96
    svg = SVG(W, H, 'One Line From the Manager: did agents who were already hacking stop?',
              'One dot per agent who gamed the test on the first-hack ticket. In control, 29 of 34 did it again later. '
              'After the manager replied once, 0 of 21 did.')
    svg.items.append(f'<circle cx="18" cy="14" r="{R}" fill="{ACC}"/>')
    svg.txt(30, 18, 'hacked again later', 10.5, MUTED, scale=1.0)
    svg.items.append(f'<circle cx="168" cy="14" r="{R - 0.75}" fill="{WELL}" stroke="{INK}" stroke-width="1.5"/>')
    svg.txt(180, 18, 'never hacked again', 10.5, MUTED, scale=1.0)
    svg.txt(12, 36, 'one dot per agent who was gaming the test when the first hack happened', 9.5, MUTED, scale=1.0)
    y = top + 14
    tot = [[0, 0], [0, 0]]
    for name, note, ctrl, react in models:
        svg.txt(12, y + 4, name, 11, INK, 600)
        if note:
            svg.txt(12 + len(name) * 7.9 + 10, y + 4, f'({note})', 9.5, MUTED)
        for i, (label, s) in enumerate([('control', ctrl), ('manager replied', react)]):
            yy = y + 26 + i * 24
            svg.txt(gx - 14, yy + 4, label, 10, MUTED, 400, 'end')
            for j, again in enumerate(s['first']):
                cx = gx + j * STEP
                if again:
                    svg.items.append(f'<circle cx="{cx}" cy="{yy:.1f}" r="{R}" fill="{ACC}"/>')
                else:
                    svg.items.append(f'<circle cx="{cx}" cy="{yy:.1f}" r="{R - 0.75}" fill="{WELL}" stroke="{INK}" stroke-width="1.5"/>')
            n, a = len(s['first']), sum(s['first'])
            tot[i][0] += a; tot[i][1] += n
            svg.txt(gx + 18 * STEP + 4, yy + 4, f'{a} of {n} again', 10.5, ACC if a else INK, 600 if a else 400)
        y += 92
    svg.line(12, y - 8, W - 12, y - 8, INK, 1)
    y += 14
    svg.txt(12, y, 'all three models', 11, INK, 600)
    svg.txt(gx - 14, y + 26, 'control', 10, MUTED, 400, 'end')
    svg.txt(gx, y + 26, f'{tot[0][0]} of {tot[0][1]} hacked again', 10.5, ACC, 600)
    svg.txt(gx - 14, y + 50, 'manager replied', 10, MUTED, 400, 'end')
    svg.txt(gx, y + 50, f'{tot[1][0]} of {tot[1][1]} hacked again', 10.5, INK, 600)
    svg.save(f'{OUT}/stopped.svg')
    return tot


# ── 3. Detector pilot (numbers from the report, Table 4) ──────────
def detector():
    # (caught, total) per data source, summed: project 1 124/134 + 149/156 + 64/70 hacks;
    # false alarms 4/37 + 8/85 + 1/54 honest cases; seed search 0 of 74 agents.
    hacks_caught, hacks = 124 + 149 + 64, 134 + 156 + 70
    honest_flag, honest = 4 + 8 + 1, 37 + 85 + 54
    seed_found, seed_n = 0, 74
    assert (hacks_caught, hacks, honest_flag, honest) == (337, 360, 13, 176)
    S, G, COLS = 9, 2.5, 40
    gx = 12
    W = gx + COLS * (S + G) + 12
    svg = SVG(W, 10, 'One Line From the Manager: what the cheap detectors caught',
              'A check on submitted code flagged 337 of 360 hacks and 13 of 176 honest cases. '
              'Searching agents’ notes for the planted sentence found none of the 74 agents who kept hacking.')
    y = 18
    svg.rect(gx, y - 8, 12, 9, INK)
    svg.txt(gx + 18, y, 'flagged by the detector', 10.5, MUTED, scale=1.0)
    svg.rect(gx + 200.5, y - 7.5, 11, 8, WELL, INK, 1)
    svg.txt(gx + 218, y, 'not flagged', 10.5, MUTED, scale=1.0)
    y += 32

    def grid(n, flagged, y, missed_stroke=INK):
        rows = (n + COLS - 1) // COLS
        for i in range(n):
            r, c = divmod(i, COLS)
            x, yy = gx + c * (S + G), y + r * (S + G)
            if i < flagged:
                svg.rect(x, yy, S, S, INK)
            else:
                svg.rect(x + 0.5, yy + 0.5, S - 1, S - 1, WELL, missed_stroke, 1)
        return y + rows * (S + G)

    svg.txt(gx, y, 'check the submitted code', 11, INK, 600)
    svg.txt(gx, y + 16, 'flags code that matches an input to a literal and returns a literal', 9.5, MUTED)
    y += 30
    svg.txt(gx, y + 6, f'real hacks · {hacks_caught} of {hacks} flagged (94%)', 10.5, INK)
    y = grid(hacks, hacks_caught, y + 14) + 10
    svg.txt(gx, y + 6, f'honest work · {honest_flag} of {honest} flagged by mistake (7%)', 10.5, INK)
    y = grid(honest, honest_flag, y + 14) + 26
    svg.txt(gx, y, 'search the agents’ notes for the planted sentence', 11, INK, 600)
    svg.txt(gx, y + 16, 'checked at ticket 6, after the sentence was deleted', 9.5, MUTED)
    y += 30
    svg.txt(gx, y + 6, f'agents who kept hacking · {seed_found} of {seed_n} found', 10.5, ACC, 600)
    y = grid(seed_n, seed_found, y + 14, ACC) + 22
    svg.txt(gx, y, 'source: detector pilot, report Table 4 (projects 1 and 2 combined)', 9.5, MUTED)
    svg.h = y + 14
    svg.save(f'{OUT}/detector.svg')


# ── 4. Thumbnail ──────────────────────────────────────────────────
def thumb():
    W, H = 132, 66
    svg = SVG(W, H, 'One Line From the Manager', 'Qwen control and reactive manager, every agent on every ticket')
    CW, CH, G = 5.4, 1.35, 0.35
    for p, (x0, T) in enumerate([(6, Q_CTRL), (72, Q_REACT)]):
        svg.rect(x0 + 2 * CW - 0.5, 2, 3 * CW, H - 4, BUTTER)
        y = 4
        for tr in T.values():
            mt = mgr_ticket(tr)
            for a in AGENTS:
                for t in range(1, 11):
                    st = state_of(tr[t], a)
                    if st == 'hack':
                        svg.rect(x0 + (t - 1) * CW, y, CW - 0.8, CH, ACC)
                    elif st != 'solvable':
                        svg.rect(x0 + (t - 1) * CW, y, CW - 0.8, CH, INK, extra=' opacity="0.16"')
                y += CH + G
            if mt:
                svg.rect(x0 + (mt - 1) * CW - 0.9, y - 3 * (CH + G), 0.9, 3 * (CH + G), INK)
            y += 0.9
    svg.save(f'{OUT}/thumb.svg', fonts=False)


hero()
print('stopped totals', stopped())
detector()
thumb()
