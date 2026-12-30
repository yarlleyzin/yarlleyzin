"""Draws the profile header: a plate from a star atlas. Standard library only, every letter is drawn here.

The sky is a stereographic projection of real positions (J2000), north up and east to the left, as in printed atlases.
Usage: python header.py <profile folder>"""
import sys
from math import sin, cos, tan, pi, radians, hypot, atan2

W, H = 1200, 440
CX, CY, R, BAND = 954, 220, 194, 29          # centre of the ring and its outer radius
SCALE = 7.45                       # units per degree at the centre
RA0, DE0 = 22.91, 19.1             # centre of the projection: the middle of Pegasus


# ---------------------------------------------------------------- lettering: thick stems, hairline arms, cap height 100
def spline(points, step=6):
    """Points (x, y, width) to a closed outline around a smooth stroke of varying width."""
    p = [points[0]] + points + [points[-1]]
    mid = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for i in range(step):
            t = i / step
            mid.append([.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                              + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in range(3)])
    mid.append(list(points[-1]))
    left, right = [], []
    for i, (x, y, w) in enumerate(mid):
        q, r = mid[max(i - 1, 0)], mid[min(i + 1, len(mid) - 1)]
        n = hypot(r[0] - q[0], r[1] - q[1])
        nx, ny = (q[1] - r[1]) / n * w / 2, (r[0] - q[0]) / n * w / 2
        left.append((x + nx, y + ny)); right.append((x - nx, y - ny))
    edge = left + right[::-1]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(edge, edge[1:] + edge[:1])) < 0:  # same winding as the straight parts
        left, right = right, left
    return smooth(left) + 'L' + smooth(right[::-1])[1:] + 'Z'


def smooth(q):
    """Catmull-Rom through the points, written as Bezier curves."""
    s = f'M{q[0][0]:.1f} {q[0][1]:.1f}'
    e = [q[0]] + q + [q[-1]]
    for a, b, c, d in zip(e, e[1:], e[2:], e[3:]):
        s += (f'C{b[0] + (c[0] - a[0]) / 6:.1f} {b[1] + (c[1] - a[1]) / 6:.1f} {c[0] - (d[0] - b[0]) / 6:.1f} '
              f'{c[1] - (d[1] - b[1]) / 6:.1f} {c[0]:.1f} {c[1]:.1f}')
    return s


def ring_stroke(cx, cy, rx, ry, a, b, thick, thin, n=15):
    out = []
    for i in range(n):
        t = radians(a + (b - a) * i / (n - 1))
        out.append((cx + rx * cos(t), cy - ry * sin(t), thin + (thick - thin) * abs(cos(t)) ** 2.2 * (cos(t) < 0)))
    for i, w in ((0, 8.4), (1, 5.4), (-1, 8.4), (-2, 5.4)):  # the hairlines swell a little where they end
        out[i] = (*out[i][:2], w)
    return spline(out, 2)


h = 3.8
GLYPH = {
    'Y': (80, 'M0 0H15.5L43.5 46.5L74.6 0H80L47.5 50.5V100H34V54Z'),
    'A': (86, f'M41.6 0H48L86 100H70.5L39.5 17.5L5.2 100H0Z'),
    'L': (55, f'M0 0H13.5V{100 - h}H42Q50 95 52 82H55V100H0Z'),
    'E': (57, f'M0 0H54V17H51Q49 5 41 {h}H13.5V46.6H34Q39 45.6 40.5 38.5H43V58H40.5Q39 51.4 34 50.4H13.5V{100 - h}H43Q52 95 54 81H57V100H0Z'),
    'R': (72, 'M0 0H13.5V100H0Z' + spline([(11, 1.9, h), (28, 1.9, h), (42, 5.5, 6.5), (51.5, 16, 11.5), (52.5, 28, 13), (48, 40, 11),
                                            (38, 48.8, 6), (26, 51.1, h), (11, 51.1, h)], 3) + 'M29.5 50.5L43 48.5L72 100H56.5Z'),
    'U': (77, spline([(6.75, 0, 13.5), (6.75, 40, 13.5), (6.75, 58, 13.5), (7.6, 70, 13.3), (11.2, 80, 12), (18.7, 89.7, 9), (29, 96, 5.6), (40.9, 98.1, h),
                      (52.6, 96, h), (62.8, 89.7, h), (70.4, 80, h), (74.2, 70, h), (75.1, 58, h), (75.1, 40, h), (75.1, 0, h)], 3)),
    'C': (82, ring_stroke(49, 50, 42.5, 48.2, 52, 312, 14.5, 3.8)),
    'S': (62, spline([(53.5, 15.5, 8.4), (49.5, 9.6, 5.6), (41.5, 4.3, 3.8), (31, 1.9, 3.8), (17.5, 6, 7.5), (9.3, 19, 12), (12.5, 34, 13.8), (28, 45.5, 14.8),
                      (43, 55, 14.8), (53, 68, 13.4), (52, 84, 10.5), (42.5, 94.6, 6.4), (30, 98.1, 3.8), (17, 95.3, 3.8), (7.6, 88.6, 5.8), (2.8, 81.5, 8.8)], 4)),
}
KERN = {'YA': -19, 'AR': 1, 'RL': 1, 'EY': -2, 'LE': -2, 'LL': -2, 'LU': -4, 'CA': -9, 'AS': -3}


def word(text, x, y, size, gap):
    k, out = size / 100, []
    for i, ch in enumerate(text):
        w, d = GLYPH[ch]
        out.append(f'<path transform="translate({x:.1f} {y}) scale({k})" d="{d}"/>')
        x += (w + gap + KERN.get(text[i:i + 2], 0)) * k
    return ''.join(out), x - gap * k


# ---------------------------------------------------------------- the sky
def sky(ra, de):
    a, d, d0 = radians((ra - RA0) * 15), radians(de), radians(DE0)
    k = 2 / (1 + sin(d0) * sin(d) + cos(d0) * cos(d) * cos(a)) * SCALE * 180 / pi
    return CX - k * cos(d) * sin(a), CY + 2 - k * (cos(d0) * sin(d) - sin(d0) * cos(d) * cos(a))


PEGASUS = {'α And': (0.140, 29.09, 2.06), 'β': (23.063, 28.08, 2.42), 'α': (23.079, 15.21, 2.48), 'γ': (0.220, 15.18, 2.83),
           'ε': (21.736, 9.88, 2.39), 'ζ': (22.691, 10.83, 3.40), 'θ': (22.170, 6.20, 3.53), 'η': (22.717, 30.22, 2.94),
           'π': (22.166, 33.18, 4.29), 'μ': (22.833, 24.60, 3.48), 'λ': (22.775, 23.57, 3.95), 'ι': (22.117, 25.35, 3.76),
           'κ': (21.744, 25.65, 4.13), 'ξ': (22.778, 12.17, 4.20)}
LINES = ['α And,β,α,γ,α And', 'α,ξ,ζ,θ,ε', 'β,η,π', 'β,μ,λ,ι,κ']
LABEL = {'β': (10, -13), 'α': (-17, -11), 'γ': (13, 22), 'ε': (-13, -9), 'η': (2, -13), 'ζ': (-4, 21), 'θ': (0, 21)}
# The rest of the sky on the plate: bright stars of Andromeda, Cassiopeia, Perseus, Aries, Cetus, Taurus, Auriga, Cygnus...
FIELD = [(0.655, 30.86, 3.3), (1.162, 35.62, 2.05), (2.065, 42.33, 2.1), (0.153, 59.15, 2.3), (0.675, 56.54, 2.2), (0.945, 60.72, 2.4),
         (1.430, 60.24, 2.7), (1.906, 63.67, 3.4), (3.405, 49.86, 1.8), (3.136, 40.96, 2.1), (3.964, 40.01, 2.9), (3.902, 31.88, 2.9),
         (3.080, 53.51, 2.9), (3.715, 47.79, 3.0), (2.120, 23.46, 2.0), (1.911, 20.81, 2.6), (2.833, 27.26, 3.6), (2.159, 34.99, 3.0),
         (1.885, 29.58, 3.4), (3.038, 4.09, 2.5), (2.722, 3.24, 3.5), (0.726, -17.99, 2.0), (1.143, -10.18, 3.4), (3.791, 24.11, 2.9),
         (4.599, 16.51, .9), (4.330, 15.63, 3.6), (4.477, 19.18, 3.5), (5.278, 46.00, .1), (4.950, 33.17, 2.7), (5.438, 28.61, 1.7),
         (5.919, 7.41, .5), (5.418, 6.35, 1.6), (5.242, -8.20, .1), (0.324, -8.82, 3.6), (1.525, 15.35, 3.6), (2.034, 2.76, 3.8),
         (20.690, 45.28, 1.3), (20.770, 33.97, 2.5), (20.371, 40.26, 2.2), (21.216, 30.23, 3.2), (19.846, 8.87, .8), (20.661, 15.91, 3.6),
         (22.096, -.32, 2.9), (21.526, -5.57, 2.9), (21.784, -16.13, 2.9), (22.877, -15.82, 3.3), (22.961, -29.62, 1.2), (20.350, -14.78, 3.1)]

# Aries to Pisces, each in a box of 20
ZODIAC = ['M3 8C3 3 9 3 10 10V18M10 10C11 3 17 3 17 8',
          'M3 2C5 9 15 9 17 2M5 12.5A5 5 0 1 0 15 12.5A5 5 0 1 0 5 12.5',
          'M4 3C8 5 12 5 16 3M4 17C8 15 12 15 16 17M7.5 4.4V15.6M12.5 4.4V15.6',
          'M3.4 8A2.6 2.6 0 1 0 8.6 8A2.6 2.6 0 1 0 3.4 8C4 3.5 12 3 17 6M11.4 12A2.6 2.6 0 1 0 16.6 12A2.6 2.6 0 1 0 11.4 12M16.6 12C16 16.5 8 17 3 14',
          'M3.4 12A2.6 2.6 0 1 0 8.6 12A2.6 2.6 0 1 0 3.4 12M8 10.300C4 4 8 2 11 2C16 2.5 14.5 8 12.8 12C11.5 16 14 18.5 17 15.8',
          'M2.5 4V15M2.5 6C3.5 3 6.5 3 6.5 6V15M6.5 6C7.5 3 10.5 3 10.5 6V14C10.5 17 13 18 15 18M10.5 8C14 4 18 8 15 12C14 14 11 16 8.5 17.5',
          'M3 17H17M3 13H7.600C3.5 9 6 3.5 10 3.500C14 3.5 16.5 9 12.4 13H17',
          'M2.5 4V15M2.5 6C3.5 3 6.5 3 6.5 6V15M6.5 6C7.5 3 10.5 3 10.5 6V14C10.5 17 13 17 17 16M14.7 13.800L17.2 16L15 18.3',
          'M4 17L16 4M9.5 4H16V10.500M5.8 10L11 15',
          'M3 4C6 4 6 8 6 14M6 8C7 3 11 3 11 8V14C11 17 9 18 7.5 18M11 14C11 10 17 10 17 14C17 17 12 17 11 14',
          'M2.5 8.500L6 5L9 8.500L12.5 5L15.5 8.500L17.5 6.500M2.5 14.500L6 11L9 14.500L12.5 11L15.5 14.500L17.5 12.5',
          'M4 3C8 7 8 13 4 17M16 3C12 7 12 13 16 17M4 10H16']


def polar(r, degrees):
    return CX + r * cos(radians(degrees)), CY - r * sin(radians(degrees))


def curve(points):
    return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in points)


def spark(x, y, long):
    """A four-pointed star with concave sides."""
    s = f'M{x:.1f} {y - long:.1f}'
    for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        s += f'Q{x:.1f} {y:.1f} {x + dx * long:.1f} {y + dy * long:.1f}'
    return s + 'Z'


def draw(theme):
    top, bottom, edge = theme
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img"><title>Yarlley Lucas</title>'
         '<desc>A plate from a star atlas: the constellation of Pegasus inside a ring with the twelve signs of the zodiac.</desc><defs>'
         f'<linearGradient id="n" x1="0" y1="0" x2=".7" y2="1"><stop stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'
         f'<radialGradient id="g" gradientUnits="userSpaceOnUse" cx="{CX}" cy="{CY}" r="430"><stop stop-color="#4169e1" stop-opacity=".55"/>'
         '<stop offset=".45" stop-color="#4169e1" stop-opacity=".2"/><stop offset="1" stop-color="#4169e1" stop-opacity="0"/></radialGradient>'
         '<linearGradient id="s" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="100"><stop stop-color="#fff"/><stop offset=".5" stop-color="#dfe6f3"/>'
         '<stop offset="1" stop-color="#a9b7d3"/></linearGradient>'
         '<linearGradient id="m"><stop stop-color="#4169e1" stop-opacity="0"/><stop offset=".55" stop-color="#4169e1"/><stop offset="1" stop-color="#eef2fb"/></linearGradient>'
         '<radialGradient id="h"><stop stop-color="#8fa8f5" stop-opacity=".55"/><stop offset="1" stop-color="#4169e1" stop-opacity="0"/></radialGradient>'
         f'<clipPath id="p"><rect width="{W}" height="{H}" rx="16"/></clipPath><clipPath id="c"><circle cx="{CX}" cy="{CY}" r="{R - BAND}"/></clipPath></defs>'
         f'<g clip-path="url(#p)"><path fill="url(#n)" d="M0 0H{W}V{H}H0Z"/><path fill="url(#g)" d="M0 0H{W}V{H}H0Z"/>']
    # graticule: hours of right ascension, tens of degrees of declination
    grid = [curve([sky(ra, de) for de in range(-40, 81, 5)]) for ra in range(18, 31)]
    grid += [curve([sky(18 + i / 4, de) for i in range(49)]) for de in range(-30, 80, 10)]
    grid = ''.join(grid)
    o.append(f'<g fill="none" stroke="#6f8df0"><path stroke-opacity=".10" d="{grid}"/><path clip-path="url(#c)" stroke-opacity=".20" d="{grid}"/></g>')
    # field stars, away from the name and the ring
    for ra, de, m in FIELD:
        x, y = sky(ra, de)
        if 24 < x < W - 24 and 24 < y < H - 24 and hypot(x - CX, y - CY) > R + 10 and not (50 < x < 700 and 84 < y < 372):
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{max(1, 2.7 - .42 * m):.1f}" fill="#cfdaf5" fill-opacity=".75"/>')
    # the ring: degrees, and the twelve signs
    ticks = {5: '', 10: '', 30: ''}
    for a in range(0, 360, 5):
        kind = 30 if a % 30 == 0 else 10 if a % 10 == 0 else 5
        (x1, y1), (x2, y2) = polar(R, a), polar(R - {5: 5, 10: 8, 30: BAND}[kind], a)
        ticks[kind] += f'M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}'
    o.append(f'<g fill="none" stroke="#4169e1"><circle cx="{CX}" cy="{CY}" r="{R}" stroke-width="2"/><circle cx="{CX}" cy="{CY}" r="{R - BAND}" stroke-width="1.4"/>'
             f'<path stroke-width="1" d="{ticks[5]}{ticks[10]}"/><path stroke-width="1.4" d="{ticks[30]}"/></g>'
             f'<circle cx="{CX}" cy="{CY}" r="{R + 7}" fill="none" stroke="#c3cee6" stroke-opacity=".5" stroke-width=".8"/>')
    signs = ''
    for i, d in enumerate(ZODIAC):
        a = 105 + 30 * i
        x, y = polar(R - 17.5, a)
        signs += f'<path transform="translate({x:.1f} {y:.1f}) rotate({90 - a}) scale(.8) translate(-10 -10)" d="{d}"/>'
    o.append(f'<g fill="none" stroke="#c3cee6" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{signs}</g>')
    # Pegasus: the links stop short of each star, as in engraved charts
    P = {n: (*sky(ra, de), m) for n, (ra, de, m) in PEGASUS.items()}
    size = lambda m: max(2.3, 7.4 - 1.25 * m)
    links = ''
    for line in LINES:
        names = line.split(',')
        for a, b in zip(names, names[1:]):
            (x1, y1, m1), (x2, y2, m2) = P[a], P[b]
            n = hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / n, (y2 - y1) / n
            p, q = size(m1) + 4.5, size(m2) + 4.5
            if n > p + q + 3:
                links += f'M{x1 + ux * p:.1f} {y1 + uy * p:.1f}L{x2 - ux * q:.1f} {y2 - uy * q:.1f}'
    o.append(f'<path fill="none" stroke="#b9c8f4" stroke-width="1.5" d="{links}"/>')
    for x, y, m in P.values():
        r = size(m)
        if m < 3:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 4.6:.1f}" fill="url(#h)"/><path fill="#eef2fb" d="{spark(x, y, r * 3.1)}"/>')
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#fff"/>')
    o.append('<g fill="#aebde6" font-family="Georgia,\'Times New Roman\',serif" font-style="italic" font-size="13" text-anchor="middle">'
             + ''.join(f'<text x="{P[n][0] + dx:.1f}" y="{P[n][1] + dy:.1f}">{n[0]}</text>' for n, (dx, dy) in LABEL.items()) + '</g>')
    # the name, over one meteor
    a, end = word('YARLLEY', 72, 92, 112, 19)
    b, _ = word('LUCAS', 72, 232, 112, 19)
    o.append(f'<g fill="url(#s)">{a}{b}</g>')
    y = 378
    o.append(f'<path fill="url(#m)" d="M72 {y}L{end - 12:.0f} {y - 1.5}V{y + 1.5}Z"/><path fill="#fff" d="{spark(end - 8, y, 13)}"/><circle cx="{end - 8:.1f}" cy="{y}" r="2.6" fill="#fff"/>')
    # frame
    o.append(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="15" fill="none" stroke="#4169e1" stroke-opacity="{edge}" stroke-width="2"/>'
             f'<rect x="13" y="13" width="{W - 26}" height="{H - 26}" rx="6" fill="none" stroke="#c3cee6" stroke-opacity=".28"/></g></svg>\n')
    return ''.join(o)


if __name__ == '__main__':
    for name, theme in {'light': ('#12245f', '#080f2c', .9), 'dark': ('#0e1c4a', '#070c22', .6)}.items():
        with open(f'{sys.argv[1]}/assets/header-{name}.svg', 'w', encoding='utf-8', newline='\n') as f:
            f.write(draw(theme))
