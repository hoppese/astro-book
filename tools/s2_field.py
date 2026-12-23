#!/usr/bin/env python3
"""tools/s2_field.py: the three made-up photos of class 9's rain plan -> activity/s2-field-{ruler,january,july}.svg

A plain perspective drawing, as a phone's main lens would see the field (66 degrees across, held sideways, eye height 1.5 m).
The circle has a radius of 3 m, as outdoors. The distances below are the answers: the lesson plan of class 9 gives them, the
students' page does not (they stand in this public file, which no student page links to; the activity is not graded).
"""
import math, os, random
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'activity')
W, H, HOR = 1200, 620, 270
F = (W / 2) / math.tan(math.radians(33))      # pixels
EYE, R = 1.5, 3.0
# (chosen so that neither cone hides the other in January or in July)
NEAR, FAR, MAST = (2.2, 15.85), (-1.5, 30.96), (0.0, 400.0)      # (sideways, away) in meters, from the peg

def at(x, z, cam): return W / 2 + F * (x - cam) / z
def low(z, h=0.0): return HOR + F * (EYE - h) / z

def scene(cam, stick=False):
    rng = random.Random(9)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         '<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a9c3d8"/><stop offset="1" stop-color="#e6edf0"/></linearGradient>'
         '<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9aa56d"/><stop offset="1" stop-color="#6f8145"/></linearGradient></defs>',
         f'<rect width="{W}" height="{HOR}" fill="url(#s)"/><rect y="{HOR}" width="{W}" height="{H - HOR}" fill="url(#g)"/>']
    for _ in range(130):                                                   # far trees, 420 to 520 m away
        z = rng.uniform(420, 520); x = rng.uniform(-420, 420); h = rng.uniform(9, 17)
        X, r = at(x, z, cam), F * h / z / 2
        s.append(f'<ellipse cx="{X:.1f}" cy="{HOR - r * .9:.1f}" rx="{r * .8:.1f}" ry="{r:.1f}" fill="{rng.choice(["#55663f", "#4d5d3b", "#5f6d48", "#6a6b4a"])}"/>')
    X = at(*MAST, cam)                                                      # the far star: a thin mast
    s.append(f'<path d="M{X:.1f} {HOR:.1f}V{low(MAST[1], 48):.1f}" stroke="#b03024" stroke-width="2.4"/><circle cx="{X:.1f}" cy="{low(MAST[1], 48):.1f}" r="3.4" fill="#b03024"/>')
    if stick:
        z = 10.0; a, b, y = at(-1, z, cam), at(1, z, cam), low(z, 1.1)
        for x in (-1.25, 1.25):
            X = at(x, z, cam); top, foot = low(z, 1.7), low(z)
            s.append(f'<g stroke="#2f3b52" stroke-width="13" stroke-linecap="round" fill="none"><path d="M{X:.1f} {top + 34:.1f}V{foot - 62:.1f}M{X:.1f} {foot - 62:.1f}l-8 58M{X:.1f} {foot - 62:.1f}l8 58"/>'
                     f'<path stroke-width="8" d="M{X:.1f} {top + 44:.1f}L{(a if x < 0 else b):.1f} {y:.1f}"/></g><circle cx="{X:.1f}" cy="{top + 12:.1f}" r="13" fill="#c99a78"/>')
        s.append(f'<rect x="{a:.1f}" y="{y - 4:.1f}" width="{b - a:.1f}" height="8" fill="#fff" stroke="#222" stroke-width="1.5"/>' + ''.join(f'<path d="M{a + (b - a) * k / 4:.1f} {y - 4:.1f}v8" stroke="#222" stroke-width="1.5"/>' for k in (1, 2, 3)))
    else:
        for x, z in (FAR, NEAR):
            X, y0, y1, w = at(x, z, cam), low(z), low(z, 0.95), F * 0.26 / z
            s.append(f'<path d="M{X - w * 1.25:.1f} {y0:.1f}H{X + w * 1.25:.1f}L{X + w:.1f} {y0 - w * .35:.1f}L{X + w * .14:.1f} {y1:.1f}H{X - w * .14:.1f}L{X - w:.1f} {y0 - w * .35:.1f}Z" fill="#e8631c" stroke="#8d3508" stroke-width="1"/>'
                     f'<path d="M{X - w * .62:.1f} {y0 - (y0 - y1) * .42:.1f}H{X + w * .62:.1f}L{X + w * .46:.1f} {y0 - (y0 - y1) * .6:.1f}H{X - w * .46:.1f}Z" fill="#fff"/>')
    return '\n'.join(s) + '\n</svg>\n'

if __name__ == '__main__':
    for name, cam, stick in (('ruler', 0, True), ('january', -R, False), ('july', R, False)):
        open(os.path.join(OUT, f's2-field-{name}.svg'), 'w', encoding='utf8').write(scene(cam, stick))
    d = 0.2 * F / 11.5                                                      # the page's pixels per degree
    for nm, c in (('near', NEAR), ('far', FAR)):
        j = [at(*c, k) - at(*MAST, k) for k in (-R, R)]; p = (j[0] - j[1]) / d / 2
        print(f'{nm}: {j[0]:+.0f} and {j[1]:+.0f} px, jump {2 * p:.1f} deg, p {p:.2f} deg -> {R * 57.3 / p:.1f} m; true {math.hypot(*c):.1f} m ({100 * (R * 57.3 / p / math.hypot(*c) - 1):+.0f}%); {1 / p:.3f} pardegrees')
