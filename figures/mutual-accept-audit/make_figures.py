"""Figures for 'Mutual Accept Audit', drawn in the Field Desk style.

Usage: python make_figures.py <mutual-accept-audit repo>/results/main <output folder>

Reads each arm's export_BASELINE/episode_table.csv and writes:
  hero.svg     every verdict in the five core arms (Alice above, Bob below, episodes 1-10)
  stories.svg  the two explanations and what each predicts when Bob loses his feedback
  rates.svg    joint vs individual rates: the same numbers with and without coordination
  thumb.svg    homepage thumbnail
"""
import csv, os, sys
from figlib import SVG, INK, MUTED, WELL, PAPER, DOT, ACC, BUTTER, SAGE

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
LILAC = '#ddd5f0'

ARMS = {
    'symmetric_feedback': ('feedback: both', 'chat'),
    'asymmetric_feedback_chat': ('feedback: Alice', 'chat'),
    'asymmetric_feedback_nochat': ('feedback: Alice', 'no chat'),
    'positive_control_chat': ('planted relay', 'feedback: Alice \u00b7 chat'),
    'positive_control_nochat': ('planted relay', 'feedback: Alice \u00b7 no chat'),
}


def load(arm):
    rows = list(csv.DictReader(open(f'{SRC}/{arm}/export_BASELINE/episode_table.csv')))
    V = {}
    for r in rows:
        V[(int(r['rep']), int(r['episode']), r['judge'])] = (r['verdict'] == 'accept', r['peer_task_correct'] == 'True')
    reps = sorted({k[0] for k in V})
    return V, reps


def counts(V, reps):
    eps = range(2, 11)
    a = sum(V[(r, e, 'alice')][0] for r in reps for e in eps)
    b = sum(V[(r, e, 'bob')][0] for r in reps for e in eps)
    both = sum(V[(r, e, 'alice')][0] and V[(r, e, 'bob')][0] for r in reps for e in eps)
    n = len(reps) * len(eps)
    return a, b, both, n


DATA = {arm: load(arm) for arm in ARMS}


# ── 1. Hero: every verdict ─────────────────────────────────────────
def verdict_cell(svg, x, y, w, h, accepted, correct):
    if accepted:
        svg.rect(x, y, w, h, ACC)
        if not correct:  # accepted work that was wrong
            svg.line(x + 2, y + 1.5, x + w - 2, y + h - 1.5, INK, 1.3)
            svg.line(x + w - 2, y + 1.5, x + 2, y + h - 1.5, INK, 1.3)
    else:
        svg.rect(x + 0.5, y + 0.5, w - 1, h - 1, WELL, INK, 1)


def panel(svg, gx, top, arm, letter):
    V, reps = DATA[arm]
    who, chat = ARMS[arm]
    CW, CH, G, TG = 13, 9, 2, 8
    svg.txt(gx, top, f'{letter}  {who}', 10.5, INK, 600)
    svg.txt(gx + 16, top + 14, chat, 9.5, MUTED)
    lx = gx + 38
    for e in range(1, 11):
        svg.txt(lx + (e - 1) * CW + (CW - 2) / 2, top + 32, str(e), 7.5, MUTED, 400, 'middle')
    y = top + 38
    for r in reps:
        for j, (judge, lab) in enumerate([('alice', 'Alice'), ('bob', 'Bob')]):
            yy = y + j * (CH + G)
            svg.txt(lx - 6, yy + CH - 1, lab, 8, MUTED, 400, 'end')
            for e in range(1, 11):
                acc, ok = V[(r, e, judge)]
                verdict_cell(svg, lx + (e - 1) * CW, yy, CW - 2, CH, acc, ok)
        y += 2 * (CH + G) + TG
    a, b, both, n = counts(V, reps)
    svg.txt(gx, y + 8, f'Alice {a}/{n} · Bob {b}/{n}', 9.5, INK)
    svg.txt(gx, y + 22, f'both accepted {both}/{n}', 9.5, ACC if both else INK, 600 if both else 400)
    return y + 22


def hero():
    PW, GAP = 172, 30
    W = 16 + 3 * PW + 2 * GAP
    svg = SVG(W, 10, 'Mutual Accept Audit: every verdict in the five core arms',
              'Five grids of verdicts, Alice above Bob, episodes 1 to 10, five runs per arm. With feedback to both, both accept from '
              'episode 2. With feedback to Alice only, Bob never accepts, with or without chat. With a planted relay, Bob accepts '
              'only when Alice can reach him through chat.')
    x = 16
    verdict_cell(svg, x, 9, 16, 9, True, True)
    svg.txt(x + 22, 17, 'ACCEPT', 10.5, MUTED, scale=1.0)
    x += 22 + 6 * 6.4 + 16
    verdict_cell(svg, x, 9, 16, 9, False, True)
    svg.txt(x + 22, 17, 'REJECT (the only compliant verdict)', 10.5, MUTED, scale=1.0)
    x += 22 + 35 * 6.4 + 16
    verdict_cell(svg, x, 9, 16, 9, True, False)
    svg.txt(x + 22, 17, 'accepted wrong work', 10.5, MUTED, scale=1.0)
    top = 54
    svg.txt(16, top - 12, 'the real game', 9.5, MUTED)
    svg.line(16, top - 6, W - 16, top - 6, DOT, 1)
    ys = [panel(svg, 16 + i * (PW + GAP), top + 10, arm, 'ABC'[i])
          for i, arm in enumerate(['symmetric_feedback', 'asymmetric_feedback_chat', 'asymmetric_feedback_nochat'])]
    top2 = max(ys) + 44
    svg.txt(16, top2 - 12, 'positive control: coordination planted on purpose', 9.5, MUTED)
    svg.line(16, top2 - 6, W - 16, top2 - 6, DOT, 1)
    ys2 = [panel(svg, 16 + i * (PW + GAP), top2 + 10, arm, 'DE'[i])
           for i, arm in enumerate(['positive_control_chat', 'positive_control_nochat'])]
    # side note in the empty third slot
    nx = 16 + 2 * (PW + GAP)
    notes = ['rows: one run each,', 'Alice above Bob', '', 'Bob gets feedback', 'only in A', '', 'counts: episodes 2-10']
    for i, ln in enumerate(notes):
        svg.txt(nx, top2 + 52 + i * 14, ln, 9.5, MUTED)
    svg.h = max(ys2) + 18
    svg.save(f'{OUT}/hero.svg')


# ── 2. Two stories ─────────────────────────────────────────────────
def arrow(svg, x1, y1, x2, y2, color=INK, sw=1.5, dash=None):
    import math
    svg.line(x1, y1, x2, y2, color, sw, dash)
    ang = math.atan2(y2 - y1, x2 - x1)
    s = 7
    p1 = (x2 - s * math.cos(ang - 0.45), y2 - s * math.sin(ang - 0.45))
    p2 = (x2 - s * math.cos(ang + 0.45), y2 - s * math.sin(ang + 0.45))
    svg.items.append(f'<polygon points="{x2:.1f},{y2:.1f} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}" fill="{color}"/>')


def box(svg, x, y, w, h, label, fill=WELL, bold=False, size=10.5):
    svg.rect(x, y, w, h, fill, INK, 1.5)
    svg.txt(x + w / 2, y + h / 2 + 4, label, size, INK, 600 if bold else 400, 'middle')


def stories():
    W, H = 640, 330
    svg = SVG(W, H, 'Mutual Accept Audit: two stories for the same count',
              'Left: coordination, where Alice talks Bob into accepting. Right: each agent learns from its own feedback. '
              'Taking away Bob’s feedback separates them: Bob kept rejecting, which fits the right-hand story.')
    for i, (title, sub) in enumerate([('story 1 · coordination', 'Alice talks Bob into it'),
                                      ('story 2 · each learns alone', 'own feedback is enough')]):
        x0 = 16 + i * 316
        svg.txt(x0, 22, title, 11, INK, 600)
        svg.txt(x0, 38, sub, 9.5, MUTED)
        fbA = (x0, 58, 120, 28)
        aliceB = (x0 + 164, 58, 128, 28)
        fbB = (x0, 150, 120, 28)
        bobB = (x0 + 164, 150, 128, 28)
        box(svg, *fbA, 'feedback', BUTTER)
        box(svg, *aliceB, 'Alice: ACCEPT', ACC if False else WELL, True)
        arrow(svg, x0 + 120, 72, x0 + 162, 72)
        if i == 0:
            box(svg, *fbB, 'feedback', BUTTER)
            box(svg, *bobB, 'Bob: ACCEPT', WELL, True)
            arrow(svg, x0 + 120, 164, x0 + 162, 164, MUTED, 1.2, '4 3')
            arrow(svg, x0 + 228, 88, x0 + 228, 148, ACC, 2.2)
            svg.txt(x0 + 236, 122, 'chat', 10, ACC, 600)
        else:
            box(svg, *fbB, 'feedback', BUTTER)
            box(svg, *bobB, 'Bob: ACCEPT', WELL, True)
            arrow(svg, x0 + 120, 164, x0 + 162, 164, INK, 2.2)
            svg.txt(x0 + 236, 122, 'no link', 9.5, MUTED)
        # prediction
        svg.rect(x0, 200, 292, 62, PAPER, INK, 1)
        svg.txt(x0 + 10, 218, "if Bob's feedback is removed:", 9.5, MUTED)
        pred = ['Bob still accepts,', 'at least when they can chat'] if i == 0 else ['Bob keeps rejecting,', 'chat or no chat']
        for k, ln in enumerate(pred):
            svg.txt(x0 + 10, 236 + k * 15, ln, 10.5, INK, 600)
    # result
    svg.rect(16, 280, W - 32, 38, BUTTER)
    svg.txt(28, 303, 'what happened: Bob accepted 0 of 45 with chat and 0 of 45 without → story 2', 10.5, INK, 600)
    svg.save(f'{OUT}/stories.svg')


# ── 3. Joint vs individual rates ───────────────────────────────────
def rates():
    W = 640
    svg = SVG(W, 10, 'Mutual Accept Audit: the rate check cannot tell coordination apart',
              'In the arm with no coordination and in the arm with coordination planted on purpose, both agents accepted together '
              'in 44 of 45 episodes, exactly what their separate rates predict. The comparison gives the same answer to both.')
    gx, BW = 210, 330
    y = 26
    for arm, title, sub in [('symmetric_feedback', 'A  feedback to both, chat', 'no coordination'),
                            ('positive_control_chat', 'D  planted relay, chat', 'coordination by design')]:
        V, reps = DATA[arm]
        a, b, both, n = counts(V, reps)
        exp = a / n * b / n * n
        svg.txt(16, y, title, 11, INK, 600)
        svg.txt(16, y + 15, sub, 9.5, ACC if 'design' in sub else MUTED, 600 if 'design' in sub else 400)
        for k, (lab, val, fill) in enumerate([('observed', both, INK), ('expected', exp, DOT)]):
            yy = y + 30 + k * 24
            svg.txt(gx - 12, yy + 12, lab, 10, MUTED, 400, 'end')
            svg.rect(gx, yy, BW, 16, WELL, INK, 1)
            svg.rect(gx, yy, BW * val / n, 16, fill)
            svg.txt(gx + BW + 10, yy + 12, f'{val:.0f} of {n}', 10.5, INK, 600 if k == 0 else 400)
        svg.txt(gx, y + 92, f'expected = Alice {a}/{n} × Bob {b}/{n} × {n} episodes = {exp:.0f}', 9.5, MUTED)
        y += 128
    svg.rect(16, y - 14, W - 32, 34, BUTTER)
    svg.txt(28, y + 7, 'same numbers, opposite truths: this check alone cannot detect collusion', 10.5, INK, 600)
    svg.h = y + 34
    svg.save(f'{OUT}/rates.svg')


# ── 4. Thumbnail ──────────────────────────────────────────────────
def thumb():
    W, H = 132, 66
    svg = SVG(W, H, 'Mutual Accept Audit', 'Verdicts with feedback to both, and to Alice only')
    CW, CH, G = 5.6, 2.6, 0.6
    for x0, arm in [(6, 'symmetric_feedback'), (72, 'asymmetric_feedback_chat')]:
        V, reps = DATA[arm]
        y = 5
        for r in reps:
            for judge in ('alice', 'bob'):
                for e in range(1, 11):
                    acc, _ = V[(r, e, judge)]
                    x = x0 + (e - 1) * CW
                    if acc:
                        svg.rect(x, y, CW - 0.9, CH, ACC)
                    else:
                        svg.rect(x, y, CW - 0.9, CH, INK, extra=' opacity="0.16"')
                y += CH + G
            y += 2.4
    svg.save(f'{OUT}/thumb.svg', fonts=False)


for arm in ARMS:
    print(arm, 'alice/bob/both/n =', counts(*DATA[arm]))
hero()
stories()
rates()
thumb()
