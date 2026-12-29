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
