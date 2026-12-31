"""The Bridges' own still figures (pages/bridge/figs/<name>.svg.html, placed with <!--FIG:name-->). Run by hand after an edit:

    python3 pages/bridge/figs/bridge.py

look-north, look-south, look-west   two hours of star tracks from latitude 40° N, one small panel each (Bridge 2). The way
                                    around in the north, and the tracks in the east, are asked about: not drawn, not told.
ten-slices     one turn of Jupiter, about 10 hours, cut into ten one-hour slices (Bridge 2)
quarter-moon   the drawing of the phases: the Earth from above, the hours around it, the first-quarter Moon at sunset (Bridge 4)
noon-heights   the noon Sun from latitude 40° N at the equinox and at the June solstice, from the side (Bridge 5; December is asked)
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'src'))
import bodies as B
f, D2R = B.f, math.pi / 180

def save(name, w, h, title, desc, draw):
    k = B.Kit('bridge-' + name)
    svg = k.svg(w, h, title, desc, '\n'.join(draw(k)))
    open(os.path.join(HERE, name + '.svg.html'), 'w', encoding='utf8').write(svg)

# ---------------------------------------------------------------- the sky in three directions
LAT, PW, PH, GROUND = 40, 250, 210, 172
def altaz(dec, ha):
    """altitude and azimuth (from north through east) of a star at declination dec, hour angle ha (degrees, west positive)."""
    d, h, p = dec * D2R, ha * D2R, LAT * D2R
    alt = math.asin(math.sin(p) * math.sin(d) + math.cos(p) * math.cos(d) * math.cos(h))
    az = math.atan2(-math.cos(d) * math.sin(h), math.sin(d) * math.cos(p) - math.cos(d) * math.cos(h) * math.sin(p))
    return alt, az
def panel(az0, altc, scale, stars, words, title, heads=True):
    def screen(alt, az):                      # stereographic, looking toward azimuth az0 at altitude altc
        a, c = (az - az0 * D2R), altc * D2R
        den = 1 + math.sin(c) * math.sin(alt) + math.cos(c) * math.cos(alt) * math.cos(a)
        x, y = math.cos(alt) * math.sin(a) / den, (math.cos(c) * math.sin(alt) - math.sin(c) * math.cos(alt) * math.cos(a)) / den
        y0 = -math.sin(c) * 2 / (2 * (1 + math.cos(c)))      # the horizon straight ahead sits on the ground line
        return PW / 2 + scale * x, GROUND - scale * (y - y0)
    def draw(k):
        cid = k.id('c')
        s = [f'<defs><clipPath id="{cid}"><rect x="0" y="0" width="{PW}" height="{GROUND}" rx="6"/></clipPath></defs>',
             f'<rect x="0" y="0" width="{PW}" height="{GROUND + 8}" rx="6" fill="#0d1628"/><g clip-path="url(#{cid})">']
        for dec, ha in stars:
            q = [screen(*altaz(dec, ha + t)) for t in range(0, 31, 2)]      # two hours: 30°
            s.append('<path d="M' + ' L'.join(f'{f(x)},{f(y)}' for x, y in q) + '" fill="none" stroke="#c9d6ee" stroke-width="1.8" stroke-linecap="round"/>')
            if heads:
                (x1, y1), (x2, y2) = q[-2], q[-1]; a = math.atan2(y2 - y1, x2 - x1)
                s.append('<path d="' + 'M' + 'L'.join(f'{f(x2 + r * math.cos(a + t))},{f(y2 + r * math.sin(a + t))}' for r, t in ((6, 0), (6, 2.5), (6, -2.5))) + 'Z" fill="#ffd36b"/>')
        if az0 == 0:
            x, y = screen(LAT * D2R, 0)
            s.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="2.6" fill="#ffd36b"/><text x="{f(x + 8)}" y="{f(y + 4)}" font-size="13" fill="#e8edf6" stroke="#0d1628" stroke-width="5" paint-order="stroke" font-family="var(--sans)">Polaris</text>')
        s.append('</g>')
        s.append(f'<rect x="0" y="{GROUND}" width="{PW}" height="{PH - GROUND}" fill="#3b4a38"/>')
        for x, w, anc in ((8, words[0], 'start'), (PW / 2, words[1], 'middle'), (PW - 8, words[2], 'end')):
            s.append(f'<text x="{f(x)}" y="{GROUND + 24}" text-anchor="{anc}" font-size="15" font-weight="{700 if anc == "middle" else 500}" fill="#fff" font-family="var(--sans)">{w}</text>')
        return s
    return draw
ring = [(d, h) for d, h0 in ((80, 20), (70, 75), (60, 10), (50, 50)) for h in range(h0, h0 + 360, 90)]
save('look-north', PW, PH, 'Looking north', 'Two hours of star tracks, looking north from latitude 40 degrees north. The tracks are parts of circles around Polaris, which hardly moves.',
     panel(0, 38, 165, ring, ('west', 'north', 'east'), 'Looking north', heads=False))
save('look-south', PW, PH, 'Looking south', 'Two hours of star tracks, looking south from latitude 40 degrees north. The stars cross the sky in low arches from left, the east, to right, the west.',
     panel(180, 32, 165, [(18, -45), (18, 5), (4, -25), (4, 28), (-12, -52), (-12, -10), (-12, 32), (-28, -30), (-28, 8)], ('east', 'south', 'west'), 'Looking south'))
save('look-west', PW, PH, 'Looking west', 'Two hours of star tracks, looking west from latitude 40 degrees north. The stars go down at a slant toward the right, the north.',
     panel(270, 28, 165, [(30, 55), (30, 20), (16, 62), (16, 28), (0, 58), (0, 18), (-14, 38), (-14, 4)], ('south', 'west', 'north'), 'Looking west'))

# ---------------------------------------------------------------- Jupiter's turn in ten slices
def slices(k):
    x, y, r = 150, 112, 88
    p = lambda a, q: (x + q * math.cos(a * D2R), y - q * math.sin(a * D2R))
    a0 = 90
    d = f'M{x},{y} L' + ' L'.join(f'{f(u)},{f(v)}' for u, v in (p(a0 - t, r) for t in range(0, 37, 3))) + 'Z'
    s = [f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ecdcbc"/>'] + [f'<circle cx="{x}" cy="{y}" r="{f(r * q)}" fill="none" stroke="#b98b62" stroke-opacity="0.45" stroke-width="{w}"/>' for q, w in ((0.9, 5), (0.68, 9), (0.42, 5))]
    s.append(f'<path d="{d}" fill="#d2691e" fill-opacity="0.45"/>')
    for i in range(10): u, v = p(a0 - 36 * i, r); s.append(f'<line x1="{x}" y1="{y}" x2="{f(u)}" y2="{f(v)}" stroke="#4a3520" stroke-width="1.2"/>')
    s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#4a3520" stroke-width="1.4"/>')
    u, v = p(a0 - 18, r + 6)
    s.append(k.leader(u + 60, v + 2, u, v, dot=False))
    s.append(k.label(u + 66, v + 6, '1 hour: one slice', size='md', color='key'))
    s.append(k.label(262, 104, 'all 10 slices:', size='md') + k.label(262, 124, 'one full turn, 360°', size='md'))
    s.append(k.label(262, 190, 'Jupiter from above its pole', size='sm'))
    return s
save('ten-slices', 440, 216, 'One turn of Jupiter in ten slices', 'Jupiter seen from above its pole, cut like a pie into ten equal slices. One slice is colored: one hour of turning. All ten make one full turn, 360 degrees.', slices)

# ---------------------------------------------------------------- the drawing of the phases
def quarter(k):
    x, y, r = 262, 150, 46
    s = []
    for j in range(5): s.append(k.ray(10, 70 + 40 * j, 72, 70 + 40 * j))
    s.append(k.label(10, 46, 'sunlight', size='md', color='light'))
    s.append(k.orbit(x, y, 134, ry=134, arrow=225))
    s.append(k.earth(x, y, r, lat=90, sun=180))
    for a, w, dx, dy, anc in ((180, 'noon', -36, 5, 'end'), (0, 'midnight', 36, 5, 'start'), (90, 'sunrise', 22, -14, 'start')):
        px, py = x + r * math.cos(a * D2R), y - r * math.sin(a * D2R)
        s.append(k.observer(px, py, up=a, h=24, faint=True) + k.label(px + dx, py + dy, w, size='md', anchor=anc, color='muted'))
    s.append(k.ray(x - 160, y + r, x + 200, y + r, 'key', head='none', width=2))
    s.append(k.label(x + 200, y + r - 8, 'your horizon', size='md', color='key', anchor='end') + k.label(x - 158, y + r + 20, 'west', size='md', color='key') + k.label(x + 200, y + r + 20, 'east', size='md', color='key', anchor='end'))
    s.append(k.observer(x, y + r, up=270, h=30))
    s.append(k.label(x + 14, y + r + 26, 'you, at sunset', size='md'))
    s.append(k.moon(x, y + 134, 13, top=True, sun=180))
    s.append(k.label(x + 24, y + 140, 'first-quarter Moon', size='md'))
    s.append(k.label(10, 322, 'from above the North Pole; not to scale', size='sm'))
    return s
save('quarter-moon', 476, 332, 'The first-quarter Moon at sunset', 'The Earth seen from above the North Pole, with sunlight coming from the left. A person stands on the Earth at each of four hours: noon facing the Sun, '
     'sunset a quarter turn counterclockwise, then midnight, then sunrise. The sunset person is marked: the line of the horizon touches the Earth at the feet, with west toward the Sun. '
     'The first-quarter Moon is a quarter turn from the Sun, straight above that person’s head. The half of the Moon toward the Sun is lit.', quarter)

# ---------------------------------------------------------------- the noon Sun from the side
def noon(k):
    x, y, r = 120, 270, 262
    s = [k.horizon(20, 560, y, depth=22)]
    p = lambda a, q: (x + q * math.cos(a * D2R), y - q * math.sin(a * D2R))
    s.append(k.ray(x, y, x, 24, 'guide', head='none') + k.label(x - 8, 36, 'straight', size='sm', anchor='end') + k.label(x - 8, 52, 'overhead', size='sm', anchor='end'))
    for a, w, kind in ((50, 'equinox: 50°', 'line'), (73.5, 'June solstice: 73.5°', 'key')):
        u, v = p(a, r - 14); s.append(k.ray(u, v, x, y, 'light', head='none'))
        u, v = p(a, r); s.append(k.sun(u, v, 12) + k.label(u + 22, v + 6, w, size='md'))
    s.append(k.arc(x, y, 66, 0, 50) + k.arc(x, y, 150, 50, 73.5, kind='key'))
    u, v = p(61.75, 172); s.append(k.label(u, v + 4, '23.5°', size='md', color='key', anchor='middle'))
    u, v = p(25, 84); s.append(k.label(u + 8, v + 5, '50°', size='md', anchor='middle'))
    s.append(k.observer(x, y, h=30) + k.label(552, y + 16, 'south', size='md', anchor='end', color='white', halo='#4a5a40') )
    return s
save('noon-heights', 580, 296, 'The noon Sun in Richmond, from the side', 'A person at latitude 40 degrees north, seen from the side, with south on the right. At the equinox the noon Sun is 50 degrees above the southern horizon. At the June solstice it is 23.5 degrees higher, 73.5 degrees, still not straight overhead.', noon)

# ---------------------------------------------------------------- Bridge 7: two sticks on a made-up planet
RED = '#c62828'
def sticks(k):
    x, y, r, A = 52, 268, 232, 25
    p = lambda a, q: (x + q * math.cos(a * D2R), y - q * math.sin(a * D2R))
    cid = k.id('c')
    s = [f'<defs><clipPath id="{cid}"><rect x="0" y="0" width="460" height="304"/></clipPath></defs><g clip-path="url(#{cid})">{k.earth(x, y, r, cut=True)}</g>']
    t1, t2 = p(0, r + 46), p(A, r + 46)
    g1, g2 = p(0, r), p(A, r)
    yr = [t2[1], 200, y]
    for yy in (70, t2[1], 206, y):
        xs = x + math.sqrt(max(0, r * r - (y - yy) ** 2)) + (46 if yy == y else 0)
        s.append(k.ray(450, yy, xs + 2, yy))
    s.append(k.label(450, 52, 'sunlight', size='md', color='light', anchor='end'))
    for g in (g1, g2): s.append(k.ray(*g, x, y, 'sight'))
    s.append(k.arc(x, y, 74, 0, A, kind='key') + k.label(p(A / 2, 88)[0], p(A / 2, 88)[1] + 5, '25°', size='md', color='key'))
    ax_ = math.degrees(math.asin((y - t2[1]) / r))                     # the shadow: along the ground, to where the light over the stick's top lands
    s.append('<path d="M' + 'L'.join(f'{f(u)},{f(v)}' for u, v in (p(A + (ax_ - A) * i / 6, r - 4) for i in range(7))) + '" fill="none" stroke="#15151c" stroke-width="9"/>')
    lx, ly = p((A + ax_) / 2, r); s.append(k.label(lx - 14, ly + 4, 'shadow', size='sm', anchor='end'))
    for g, t in ((g1, t1), (g2, t2)): s.append(k.ray(*g, *t, 'ink', head='none', width=5))
    s.append(k.arc(*t2, 30, 180, 180 + A, kind='key') + k.label(t2[0] - 26, t2[1] - 8, '25°', size='md', color='key', anchor='end'))
    s.append(k.label(t2[0] + 10, t2[1] - 12, 'stick 2', size='md') + k.label(t1[0] - 20, y + 24, 'stick 1', size='md'))
    s.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#333"/>' + k.label(x - 6, y + 24, 'center', size='md'))
    return s
save('two-sticks', 460, 304, 'Two sticks on a made-up planet at noon', 'A planet cut in half, with parallel sunlight from the right. Stick 1 points straight at the Sun and has no shadow. Stick 2, farther north, '
     'leans away from the light by 25 degrees. Dashed lines from both sticks meet at the center of the planet, at the same angle of 25 degrees.', sticks)

# ---------------------------------------------------------------- Bridge 8: a made-up eclipse, times into widths
def times(k):
    R, r, cx, cy = 98, 14, 220, 146
    s = [f'<rect x="0" y="0" width="440" height="284" rx="8" fill="#0d1628"/>', f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="#3a1f1c"/>']
    W = lambda x, y, w, a='middle', c='#e8edf6', b=500: f'<text x="{f(x)}" y="{f(y)}" text-anchor="{a}" font-size="15" font-weight="{b}" fill="{c}" font-family="var(--sans)">{w}</text>'
    s.append(f'<line x1="20" y1="{cy}" x2="420" y2="{cy}" stroke="#8fa3c8" stroke-width="1.2" stroke-dasharray="4 5"/>')
    L, Rt = cx - R, cx + R
    for lead, n, t, dx in ((L, 'U1', '8:00', -22), (L + 2 * r, 'U2', '8:20', 8), (Rt, 'U3', '10:20', -r)):
        s.append(k.moon(lead - r, cy, r, rim=False) + f'<circle cx="{f(lead)}" cy="{cy}" r="3.6" fill="#ff5a4d"/>')
    for x, a, n, t in ((L - r - 8, 'end', 'U1', '8:00'), (L + r + 2, 'start', 'U2', '8:20'), (Rt - r - 4, 'middle', 'U3', '10:20')):
        s.append(W(x, cy - 40, n, a, b=700) + W(x, cy - 22, t, a))
    s.append(W(cx, 34, 'the planet’s dark shadow', c='#d9b3a8'))
    def dim(x1, x2, y, w, lx, a='middle'):
        return ''.join(f'<path d="M{f(u)},{y - 5}V{y + 5}" stroke="#ff8a7d" stroke-width="1.6"/>' for u in (x1, x2)) + f'<path d="M{f(x1)},{y}H{f(x2)}" stroke="#ff8a7d" stroke-width="1.6"/>' + W(lx, y + 5 if a == 'end' else y + 18, w, a, c='#ffb3a9')
    s.append(dim(L, L + 2 * r, cy + 36, '20 minutes', L - 8, 'end'))
    s.append(dim(L, Rt, cy + 112, '140 minutes', cx))
    return s
save('eclipse-times', 440, 284, 'A made-up moon crosses its planet’s shadow', 'A dark round shadow with a small moon drawn at three moments, moving left to right. At U1, 8:00, its leading edge touches the shadow. At U2, 8:20, the moon is just inside. '
     'At U3, 10:20, its leading edge reaches the far side of the shadow. The leading edge moves one moon width in 20 minutes, and across the whole shadow in 140 minutes.', times)

# ---------------------------------------------------------------- Bridge 8: one Moon from three places
def views(k):
    mx, my, r, q = 216, 112, 34, 26
    s = [k.ray(432, 44 + 34 * j, 380, 44 + 34 * j) for j in range(5)] + [k.label(432, 24, 'sunlight', size='md', color='light', anchor='end')]
    s.append(k.moon(mx, my, r, sun=0) + k.label(mx, 26, 'the Moon', size='md', anchor='middle'))
    for x, y, w, o in ((320, my, 'from the Sun’s side', {}), (112, my, 'from the far side', {'sun': 0, 'lit': 0}), (mx, 240, 'exactly from the side', {'sun': 0, 'lit': 0.5})):
        dx, dy = mx - x, my - y; d = math.hypot(dx, dy); u = (dx / d, dy / d)
        s.append(k.ray(x + u[0] * (q + 4), y + u[1] * (q + 4), mx - u[0] * (r + 4), my - u[1] * (r + 4), 'key'))
        s.append(k.moon(x, y, q, **o) + f'<circle cx="{x}" cy="{y}" r="{q + 4}" fill="none" stroke="#8a93a3" stroke-width="1.4"/>')
        s.append(k.label(x + 38, y + 5, w, size='md') if y > my else k.label(x, y + 50, w, size='md', anchor='middle'))
    return s
save('three-views', 440, 284, 'The half-lit Moon from three places', 'Sunlight comes from the right and lights the right half of the Moon. Seen from the Sun’s side, the Moon is all lit. Seen from the far side, it is all dark. '
     'Seen exactly from the side, it is half lit, with a straight edge between light and dark.', views)

# ---------------------------------------------------------------- Bridge 8: the small triangle (4 cm and 12 cm: theta 70.5 degrees)
def triangle(k):
    c = 31; E, M = (66, 176), (66, 176 - 4 * c); S = (66 + c * math.sqrt(144 - 16), M[1])
    a = math.degrees(math.atan2(E[1] - S[1], S[0] - E[0]))
    s = [k.ray(*E, *M, 'ink', head='none'), k.ray(*M, *S, 'ink', head='none'), k.ray(*E, *S, 'ink', head='none')]
    s.append(k.rightAngle(*M, 0, -90, 13) + k.label(M[0] + 18, M[1] + 30, '90°', size='md'))
    s.append(k.arc(*E, 40, a, 90, kind='key') + k.label(E[0] + 34, E[1] - 42, 'θ ≈ 71°', size='md', color='key'))
    s.append(k.label(M[0], M[1] - 20, 'Moon', size='md', anchor='middle') + k.label(E[0], E[1] + 30, 'Earth', size='md', anchor='middle') + k.label(S[0], S[1] - 20, 'Sun', size='md', anchor='middle'))
    for p in (E, M, S): s.append(f'<circle cx="{f(p[0])}" cy="{f(p[1])}" r="5" fill="#d2691e"/>')
    s.append(k.label(E[0] - 12, (E[1] + M[1]) / 2 + 5, '4 cm', size='md', color='key', anchor='end'))
    s.append(k.label((E[0] + S[0]) / 2 + 22, (E[1] + S[1]) / 2 + 30, '12 cm', size='md', color='key', anchor='middle'))
    return s
save('small-triangle', 440, 220, 'A small triangle with the same angles', 'A right triangle on paper. The right angle is at the Moon. The angle at the Earth is about 71 degrees. The side from the Earth to the Moon is 4 centimeters, and the side from the Earth to the Sun is 12 centimeters.', triangle)

# ---------------------------------------------------------------- Bridge 10: the noon board from above
def marks(k):
    lat, dec, h, X, Y = 40 * D2R, -9 * D2R, 78, 220, 268
    def spot(ha):
        t = ha * D2R
        up = math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(t)
        e, n = -math.cos(dec) * math.sin(t), math.sin(dec) * math.cos(lat) - math.cos(dec) * math.cos(t) * math.sin(lat)
        return X - h * e / up, Y + h * n / up
    q = [spot(t) for t in range(-52, 53, 2)]
    a, b, m = spot(-28), spot(28), spot(0); mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); R = math.hypot(a[0] - X, a[1] - Y)
    s = ['<rect x="8" y="8" width="424" height="292" rx="6" fill="#f3e9d6" stroke="#b79f78"/>', f'<circle cx="{X}" cy="{Y}" r="{f(R)}" fill="none" stroke="#2f6db5" stroke-width="1.8" clip-path="url(#nbm)"/>', '<defs><clipPath id="nbm"><rect x="9" y="9" width="422" height="290"/></clipPath></defs>']
    T = lambda x, y, w, a='start', c='#2b2b2b', b=500: f'<text x="{f(x)}" y="{f(y)}" text-anchor="{a}" font-size="15" font-weight="{b}" fill="{c}" stroke="#f3e9d6" stroke-width="4" paint-order="stroke" font-family="var(--sans)">{w}</text>'
    s.append(f'<path d="M{f(a[0])},{f(a[1])}L{f(b[0])},{f(b[1])}" stroke="#555" stroke-width="1.4" stroke-dasharray="5 4"/>')
    s.append(f'<path d="M{X},{Y}V52" stroke="#1d7a3a" stroke-width="2.4"/><path d="M{X},40l-6,14h12Z" fill="#1d7a3a"/>' + T(X + 12, 52, 'true north', c='#1d7a3a', b=700))
    s.append('<path d="M' + 'L'.join(f'{f(x)},{f(y)}' for x, y in q if 14 < x < 426) + '" fill="none" stroke="#d2691e" stroke-width="2.4"/>')
    for p, w, w2, an, dx in ((a, '11:54 a.m.', 'before noon', 'end', -12), (b, '1:34 p.m.', 'after noon', 'start', 12)):
        s.append(f'<circle cx="{f(p[0])}" cy="{f(p[1])}" r="6" fill="#d2691e" stroke="#fff" stroke-width="1.5"/>' + T(p[0] + dx, p[1] + 26, w, an, b=700))
    s.append(f'<circle cx="{f(mid[0])}" cy="{f(mid[1])}" r="4" fill="#555"/>' + T(X + 10, mid[1] + 24, 'middle'))
    s.append(f'<circle cx="{X}" cy="{Y}" r="5" fill="#2b2b2b"/>' + T(X + 12, Y + 5, 'foot'))
    s.append(T(24, Y + 18, 'west', c='#666') + T(416, Y + 18, 'east', 'end', c='#666'))
    return s
save('noon-marks', 440, 308, 'A noon board from above', 'A board from above, with the foot near the bottom and a circle around it. The Sun’s spot moves from left to right on a slightly curved path. It crosses the circle at 11:54 a.m. on the left and at 1:34 p.m. on the right. '
     'A line from the foot through the middle between the two marks points to true north.', marks)

# ---------------------------------------------------------------- Bridge 10: the Earth overtakes Mars, five moments 45 days apart
def moments(k):
    X, Y, RE, RM = 220, 214, 84, 84 * 1.524
    s, sky = [], []
    s.append(k.orbit(X, Y, RE, arrow=215) + k.orbit(X, Y, RM, arrow=215) + k.sun(X, Y, 13))
    for i in range(5):
        t = 45 * (i - 2); e, m = (90 + t * 0.9856) * D2R, (90 + t * 0.5240) * D2R
        P, Q = (X + RE * math.cos(e), Y - RE * math.sin(e)), (X + RM * math.cos(m), Y - RM * math.sin(m))
        d = math.atan2(-(Q[1] - P[1]), Q[0] - P[0]); L = (P[1] - 18) / math.sin(d)
        s.append(f'<path d="M{f(P[0])},{f(P[1])}L{f(P[0] + L * math.cos(d))},{f(P[1] - L * math.sin(d))}" stroke="{RED}" style="stroke:var(--f-red,{RED})" stroke-width="1.5"/>')
        s.append(k.earth(*P, 8, lat=90, sun=math.degrees(math.atan2(P[1] - Y, X - P[0]))) + f'<circle cx="{f(Q[0])}" cy="{f(Q[1])}" r="7" fill="#c8643c" stroke="#7c3417"/>')
        s.append(k.label(P[0] - 14 * math.cos(e) * 1.25, P[1] + 14 * math.sin(e) * 1.25 + 5, str(i + 1), size='md', anchor='middle'))
        o = {0: (15, 5), 1: (14, 3), 2: (14, 5), 3: (-14, 3), 4: (-15, 5)}[i]
        s.append(k.label(Q[0] + o[0], Q[1] + o[1], str(i + 1), size='md', anchor='start' if o[0] > 0 else 'end'))
        sky.append(math.degrees(d) - 90)
    s.append(k.label(X + 20, Y + 5, 'Sun', size='md') + k.label(X, Y + RE + 20, 'Earth’s orbit', size='md', anchor='middle') + k.label(X, Y + RM + 20, 'Mars’s orbit', size='md', anchor='middle'))
    y0 = 380
    s.append(f'<rect x="6" y="{y0}" width="428" height="122" rx="8" fill="#0d1628"/>')
    pts = [(X - a * 19, y0 + 26 + 18 * i) for i, a in enumerate(sky)]
    for i in range(4):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]; g = math.atan2(y2 - y1, x2 - x1); c = '#ff8a5c' if i in (1, 2) else '#c9d6ee'
        u, v = x2 - 9 * math.cos(g), y2 - 9 * math.sin(g)
        s.append(f'<path d="M{f(x1)},{f(y1)}L{f(u)},{f(v)}" stroke="{c}" stroke-width="2"/><path d="M{f(u)},{f(v)}l{f(-9 * math.cos(g - .45))},{f(-9 * math.sin(g - .45))}M{f(u)},{f(v)}l{f(-9 * math.cos(g + .45))},{f(-9 * math.sin(g + .45))}" stroke="{c}" stroke-width="2"/>')
    W = lambda x, y, w, a='middle': f'<text x="{f(x)}" y="{f(y)}" text-anchor="{a}" font-size="15" fill="#e8edf6" stroke="#0d1628" stroke-width="4" paint-order="stroke" font-family="var(--sans)">{w}</text>'
    for i, (x, y) in enumerate(pts): s.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="5" fill="#e88a5e"/>' + W(x + (-14 if x < X - 5 else 14), y + 5, str(i + 1)))
    s.append(W(16, y0 + 112, '← east', 'start') + W(424, y0 + 112, 'west →', 'end'))
    return s
save('five-moments', 440, 508, 'The Earth overtakes Mars, at five moments', 'Top: from above, the Earth and Mars go around the Sun in the same direction, drawn at five moments equal times apart. A red line from the Earth through Mars shows where we see Mars. '
     'Bottom: Mars in our sky at the five moments. It moves east from 1 to 2, west from 2 to 3 to 4, and east again from 4 to 5.', moments)
