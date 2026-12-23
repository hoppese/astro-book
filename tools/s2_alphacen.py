#!/usr/bin/env python3
"""Writes the star list and the three places of Alpha Centauri A into activity/s2-alpha-cen.js (class 10 of the draft second semester).
Background: the real stars of Gaia DR3 around the pair (GAVO, dc.g-vo.org), magnitude G below 15.5, moved nowhere (they are far away).
Alpha Centauri: Kervella et al. 2016 (parallax 0.747") and Akeson et al. 2021 (0.750"): 0.750" used; proper motion of the pair
-3.640", +0.700" a year. The pair's own 80-year orbit is left out: over one year it only adds a steady drift.
Run: python3 tools/s2_alphacen.py   (asks GAVO once; needs the internet)"""
import urllib.request, urllib.parse, math, json, re, os
RA, DEC, PLX, PMRA, PMDEC = 219.90206, -60.83399, 0.750, -3.640, 0.700      # J2000 place of A, degrees; arcseconds
SCALE, W, H = 0.4, 600, 450                                                    # arcseconds a pixel
D = math.pi / 180
def earth(jd):                                                                  # heliocentric place of the Earth, au, equatorial (Astronomical Almanac's low-precision Sun, reversed)
    n = jd - 2451545.0; g = (357.528 + 0.9856003 * n) * D; l = (280.460 + 0.9856474 * n) * D + (1.915 * math.sin(g) + 0.020 * math.sin(2 * g)) * D; r = 1.00014 - 0.01671 * math.cos(g); e = 23.439 * D
    return -r * math.cos(l), -r * math.sin(l) * math.cos(e), -r * math.sin(l) * math.sin(e)
def place(jd):                                                                  # east, north of the J2000 place, arcseconds
    t = (jd - 2451545.0) / 365.25; X, Y, Z = earth(jd); a, d = RA * D, DEC * D
    return PMRA * t + PLX * (X * math.sin(a) - Y * math.cos(a)), PMDEC * t + PLX * (X * math.cos(a) * math.sin(d) + Y * math.sin(a) * math.sin(d) - Z * math.cos(d))
DATES = [('February 19, 2025', 2460725.7), ('August 21, 2025', 2460908.7), ('February 19, 2026', 2461090.95)]
P = [place(j) for _, j in DATES]
E0, N0 = P[0][0] + 6, P[0][1] - 4                                               # middle of the pictures
q = f"SELECT ra, dec, phot_g_mean_mag FROM gaia.dr3lite WHERE DISTANCE(POINT(ra,dec),POINT({RA + E0/3600/math.cos(DEC*D)},{DEC + N0/3600}))<0.045 AND phot_g_mean_mag<15.5"
u = 'https://dc.g-vo.org/tap/sync?' + urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q))
px = lambda e, n: (round(W / 2 - (e - E0) / SCALE, 2), round(H / 2 - (n - N0) / SCALE, 2))     # north up, east left
stars = []
for l in urllib.request.urlopen(u, timeout=90).read().decode().split()[1:]:
    r, d, g = map(float, l.split(',')); x, y = px((r - RA) * 3600 * math.cos(DEC * D), (d - DEC) * 3600)
    if -5 < x < W + 5 and -5 < y < H + 5 and g > 5: stars.append([round(x, 1), round(y, 1), round(g, 1)])
f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'activity', 's2-alpha-cen.js'); data = f"const DATA = {json.dumps(dict(w=W, h=H, scale=SCALE, dates=[d for d, _ in DATES], places=[px(*p) for p in P], stars=stars), separators=(',', ':'))};"
if os.path.exists(f):
    t = open(f, encoding='utf8').read(); t = re.sub(r'^const DATA = .*;$', lambda m: data, t, count=1, flags=re.M); open(f, 'w', encoding='utf8').write(t)
(x1, y1), (x2, y2), (x3, y3) = map(lambda p: px(*p), P); m = ((x1 + x3) / 2, (y1 + y3) / 2); s = math.hypot(x2 - m[0], y2 - m[1]) * SCALE
print(len(stars), 'stars; places', [px(*p) for p in P], f'jump {s:.3f}" -> p {s/2:.3f}", {2/s:.2f} pc')
