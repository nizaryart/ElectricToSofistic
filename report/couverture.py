"""Cover of the report -> svg/couverture.svg
A man listens to the synthesizer: cubist line drawing, thick black lines, planes of black and cream, colour around him.
His headphone is a Smith chart and its cable goes to the synthesizer. Every shape is in millimetres on the A4 page; the text is in rapport.typ."""
import os, numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiLineString, GeometryCollection, box
from shapely.ops import unary_union, split
from shapely import affinity
INK, NAVY, ROUGE, CORAL, TEAL, SAGE, OCHRE, CREAM, SHADE = "#14202c", "#0f2a3d", "#b5303b", "#dd6b55", "#1b7f79", "#93bfb4", "#dfa540", "#f6eddd", "#e4d3b1"
TONE = {NAVY: "#17384f", ROUGE: "#8f2331", TEAL: "#14605f", SAGE: "#b5d3ca"}        # second tone of a plane
PANEL = box(0, 0, 88, 297); TAU = 2*np.pi        # the coloured part of the page

# ---------- drawing tools
f = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
def P(*a): return Polygon(a)
def pts_d(p, close=False): return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in p) + ("Z" if close else "")
def D(g):
    if isinstance(g, (list, np.ndarray)): return pts_d(g)
    if g.is_empty: return ""
    if g.geom_type == "Polygon": return pts_d(g.exterior.coords[:-1], 1) + "".join(pts_d(r.coords[:-1], 1) for r in g.interiors)
    if g.geom_type in ("LineString", "LinearRing"): return pts_d(g.coords)
    if g.geom_type == "Point": return ""
    return "".join(D(q) for q in g.geoms)
class Art:
    def __init__(s): s.o, s.defs, s.k = [], [], 0
    def fill(s, g, c): s.o.append(f'<path d="{D(g)}" fill="{c}" fill-rule="evenodd"' + "/>")
    def line(s, g, c=INK, w=1., cap="round", join="round"):
        d = D(g)
        if d: s.o.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{f(w)}" stroke-linecap="{cap}" stroke-linejoin="{join}"' + "/>")
    def shape(s, g, c, w=1., ink=INK): s.fill(g, c); s.line(g, ink, w)
    def clip(s, g): s.k += 1; s.defs.append(f'<clipPath id="c{s.k}"><path d="{D(g)}" clip-rule="evenodd"/></clipPath>'); s.o.append(f'<g clip-path="url(#c{s.k})">')
    def end(s): s.o.append("</g>")
    def save(s, n): open(n, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 210 297" width="210mm" height="297mm"><defs>{"".join(s.defs)}</defs>{"".join(s.o)}</svg>')
def spline(p, n=24, closed=False):        # smooth curve through the points (centripetal Catmull-Rom)
    p = [np.array(q, float) for q in p]; p = [p[-1]]+p+[p[0], p[1]] if closed else [2*p[0]-p[1]]+p+[2*p[-1]-p[-2]]; out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        t0 = 0; t1 = t0+max(np.linalg.norm(b-a), 1e-6)**.5; t2 = t1+max(np.linalg.norm(c-b), 1e-6)**.5; t3 = t2+max(np.linalg.norm(d-c), 1e-6)**.5
        for t in np.linspace(t1, t2, n, endpoint=False):
            A = (t1-t)/(t1-t0)*a+(t-t0)/(t1-t0)*b; B = (t2-t)/(t2-t1)*b+(t-t1)/(t2-t1)*c; C = (t3-t)/(t3-t2)*c+(t-t2)/(t3-t2)*d
            E = (t2-t)/(t2-t0)*A+(t-t0)/(t2-t0)*B; F = (t3-t)/(t3-t1)*B+(t-t1)/(t3-t1)*C; out.append(tuple((t2-t)/(t2-t1)*E+(t-t1)/(t2-t1)*F))
    return out if closed else out+[tuple(p[-2])]
def arc(cx, cy, r, a0, a1, n=60): t = np.radians(np.linspace(a0, a1, n)); return [(cx+r*np.cos(q), cy+r*np.sin(q)) for q in t]     # degrees, 0 = right, 90 = down
def disc(cx, cy, r): return Polygon(arc(cx, cy, r, 0, 360, 121)[:-1])
def half(cx, cy, r, a): return Polygon(arc(cx, cy, r, a, a+180, 61))
def homo(q):                              # unit square -> any quadrilateral, with perspective
    A, b = [], []
    for (u, v), (x, y) in zip(((0, 0), (1, 0), (1, 1), (0, 1)), q): A += [[u, v, 1, 0, 0, 0, -x*u, -x*v], [0, 0, 0, u, v, 1, -y*u, -y*v]]; b += [x, y]
    h = np.linalg.solve(A, b); return lambda u, v: ((h[0]*u+h[1]*v+h[2])/(h[6]*u+h[7]*v+1), (h[3]*u+h[4]*v+h[5])/(h[6]*u+h[7]*v+1))
def keys(q, n, first=0, deep=.62, wide=.3):
    M = homo(q); bk = [i for i in range(1, n) if (i+first) % 7 in (1, 2, 4, 5, 6)]
    return dict(out=Polygon([M(0, 0), M(1, 0), M(1, 1), M(0, 1)]), sep=[[M(i/n, deep if i in bk else 0), M(i/n, 1)] for i in range(1, n)], black=[Polygon([M((i-wide)/n, 0), M((i+wide)/n, 0), M((i+wide)/n, deep), M((i-wide)/n, deep)]) for i in bk])
def ticks(cx, cy, r0, r1, a0=130, a1=410, n=11): return MultiLineString([[(cx+r0*np.cos(t), cy+r0*np.sin(t)), (cx+r1*np.cos(t), cy+r1*np.sin(t))] for t in np.radians(np.linspace(a0, a1, n))])
def smith(cx, cy, R, rs=(.3, 1, 2.6), xs=(.4, 1, 2.2), rot=0):
    U = Point(0, 0).buffer(1, 90); L = [Point(r/(1+r), 0).buffer(1/(1+r), 60).exterior for r in rs]+[LineString([(-1, 0), (1, 0)])]
    for x in xs:
        for s in (1, -1): L.append(Point(1, s/x).buffer(1/x, 120).exterior.intersection(U))
    g = GeometryCollection([q for l in L for q in (l.geoms if hasattr(l, "geoms") else [l])]); return affinity.translate(affinity.rotate(affinity.scale(g, R, R, origin=(0, 0)), rot, origin=(0, 0)), cx, cy)
def grain(g, step, seed, ang):             # lines of the wood
    rng = np.random.default_rng(seed); x0, y0, x1, y1 = g.bounds; c = g.centroid; m = max(x1-x0, y1-y0)*.8; X = np.linspace(-m, m, 160); ph = rng.uniform(0, TAU, 6); L = []
    for y in np.arange(-m, m, step):
        Y = y+.9*np.sin(X/23+ph[0]+y/19)+.5*np.sin(X/9+ph[1]+y/7)
        L.append(LineString(np.c_[X+c.x, Y+c.y]))
    return affinity.rotate(MultiLineString(L), ang, origin=(c.x, c.y)).intersection(g)
def cut(x0, y0, x1, y1, k=6): dx, dy = x1-x0, y1-y0; return LineString([(x0-k*dx, y0-k*dy), (x1+k*dx, y1+k*dy)])       # a very long line through two points
def facets(g, cuts):      # cut a plane into pieces; two neighbours never have the same tone
    P_ = [g]
    for c in cuts: P_ = [q for p in P_ for q in (split(p, c).geoms if p.intersects(c) else [p])]
    out = []
    for p in P_:
        o = p.representative_point(); n = 0
        for c in cuts: (a, b), (d, e) = c.coords; n += (d-a)*(o.y-b)-(e-b)*(o.x-a) > 0
        out.append((p, n % 2))
    return out
def paint(a, g, c, cuts):
    a.fill(g, c)
    for p, n in facets(g, cuts):
        if n: a.fill(p, TONE[c])
def knob(a, cx, cy, r, ang, c1, c2, ink, w=.9):
    a.line(ticks(cx, cy, r*1.04, r*1.28), ink, w*.7)
    b = r*.86; a.fill(disc(cx, cy, b), c1); a.fill(half(cx, cy, b, ang+90), c2); a.line(disc(cx, cy, b), ink, w); t = np.radians(ang); a.line([(cx+.12*r*np.cos(t), cy+.12*r*np.sin(t)), (cx+.8*r*np.cos(t), cy+.8*r*np.sin(t))], INK if c1 == CREAM else ink, w*1.25)
def keyboard(a, q, n, first, ground, black, ink, w=.9, sepw=.5):
    k = keys(q, n, first); a.fill(k["out"], ground); [a.line(s, ink, sepw) for s in k["sep"]]; [a.fill(b, black) for b in k["black"]]; a.line(k["out"], ink, w); return k
def pen(p, w, smooth=True, n=14):      # a painted line: round ends, width that changes along the way
    q = np.array(spline(p, n) if smooth else p, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; s /= s[-1]; w = w if isinstance(w, (list, tuple)) else (w, w); W = np.interp(s, np.linspace(0, 1, len(w)), w)/2
    C = [Point(*c).buffer(max(r, .05), 10) for c, r in zip(q, W)]; return unary_union([unary_union([a, b]).convex_hull for a, b in zip(C, C[1:])])

# ---------- the man
def man(a, cable):
    ink = lambda *k, **q: a.fill(pen(*k, **q), INK)
    # neck
    neck = Polygon([(47, 112), (42, 127), (37.6, 133.5), (40.4, 139), (38.5, 149), (47, 153), (61, 155), (75, 153), (82, 149), (77, 118), (73, 92)]); a.fill(neck, CREAM)
    a.fill(P((62, 100), (75, 96), (82, 149), (75, 153), (66, 154.4)), SHADE); a.fill(P((44, 119), (67, 105), (74, 94), (76, 112), (57, 129), (41.6, 128)), INK)
    ink([(43.4, 122), (42, 127), (37.8, 133.4), (40.2, 139), (38.6, 150)], (1.2, 2, 2.2), smooth=False); ink([(57, 128), (55.5, 150)], (1.2, .6), smooth=False); ink([(66, 121), (69, 150)], (1.1, .6), smooth=False); ink([(73.8, 90), (77, 113), (81.8, 150)], (1.6, 2.1, 2.2), smooth=False)
    collar = [(37, 148.4), (47, 152.6), (61, 154.2), (75, 152.6), (83.4, 148)]; a.fill(pen(collar, 6.4), INK); a.fill(pen(collar, 3.2), CREAM); [a.fill(pen([(x, y-1.6), (x+.5, y+1.6)], .7), INK) for x, y in spline(collar, 7)]
    # face
    c = [(24, 36), (17.2, 52), (18, 61), (14.6, 71), (16.4, 84), (18.4, 95), (20.6, 106), (25.6, 117), (35, 121.6), (46, 120), (67, 106.5), (73.4, 90), (75, 62), (70, 40), (56, 30), (38, 28)]
    face = Polygon(spline(c, 12, closed=True)); a.fill(face, CREAM)
    side = P((59, 40), (80, 40), (80, 96), (67, 110), (45.5, 124), (44, 99), (57, 76)).intersection(face); a.fill(side, SHADE)
    front = P((40, 24), (15, 24), (10, 72), (15.6, 84.5), (30.6, 51), (37, 35)).intersection(face); a.fill(front, INK)                       # the far side of the face, in the shadow
    a.fill(Polygon(spline([(15.6, 60.6), (20, 57), (26.6, 59.4), (22.6, 63.6)], 8, closed=True)).intersection(front.buffer(-.6)), CREAM); a.fill(disc(19.8, 60.4, 1.9).intersection(front.buffer(-.6)), INK)
    a.fill(P((30.6, 51), (35.5, 60), (34, 78), (31, 84), (16, 84)), CREAM); a.fill(P((31.2, 50.4), (36, 60.6), (33.8, 76.6), (28.4, 68.6), (27.4, 58.4)), SHADE); ink([(35.4, 65.6), (33.8, 75.6)], (.9, .6), smooth=False)
    ink([(37, 34), (30.6, 51), (15.4, 83.4)], (1.4, 2.4, 3), smooth=False); ink([(15.4, 83.4), (24, 85.4), (30.4, 84.4), (34.8, 80.6), (33.6, 76.2), (30.4, 77)], (3, 2.4, 1.8, 1.2))     # nose
    # eye
    up = [(34.6, 64.4), (40, 58), (47, 55.4), (54, 57), (61.6, 62.6)]; lo = [(34.6, 64.4), (41, 66.6), (48.6, 66.8), (55, 65.2), (61.6, 62.6)]
    a.fill(Polygon(spline(up, 12)+spline(lo, 12)[::-1]), "white"); eye = Polygon(spline(up, 12)+spline(lo, 12)[::-1]); a.fill(disc(43.6, 61.6, 4.7).intersection(eye), TEAL); a.line(disc(43.6, 61.6, 4.7).exterior.intersection(eye), INK, .9); a.fill(disc(43.6, 61.4, 2.1).intersection(eye), INK)
    lid = Polygon(spline(up, 12)+spline([(34.6, 64.4), (41, 60.6), (48, 59.4), (55, 60.2), (61.6, 62.6)], 12)[::-1]); a.fill(lid, SHADE); ink([(34.6, 64.4), (41, 60.6), (48, 59.4), (55, 60.2), (61.6, 62.6)], (1, 1.9, 2, 1.2)); ink(up, (1, 1.4, 1.4, .8)); ink(lo, (1, 1, .8))
    ink([(37, 69.4), (45, 72), (54, 70), (60, 65.6)], (.5, .8, .5)); ink([(38.4, 71), (38.4, 79), (56, 79), (56, 69.6)], .7, smooth=False)
    ink([(33.8, 50.4), (41, 46.6), (49.6, 45.8), (62, 51)], (3.4, 3.9, 3, .8))
    # mouth and chin
    a.fill(P((19, 95.2), (24, 91.6), (27.6, 93.4), (31.4, 91.2), (43, 98.4), (30, 97.6)), SHADE); ink([(18.6, 95.2), (24, 91.6), (27.6, 93.4), (31.4, 91.2), (43, 98.4)], (1.1, 1.3, 1.1), smooth=False); ink([(18.6, 95.2), (28, 97.8), (43.4, 98.4)], (1.4, 1.8, 1.6), smooth=False)
    ink([(21.6, 97.4), (24.6, 103.4), (33.4, 104.4), (43, 98.6)], (1.1, 1.6, 1.1), smooth=False); ink([(24.4, 86), (25.6, 91)], (1, .8), smooth=False)
    a.fill(P((26.6, 104), (30.4, 104.2), (32.6, 121.6), (28.4, 119.6)), INK)
    # cheek
    ink([(60.8, 63.4), (57, 76), (44.4, 98.6)], (1, .9, 1), smooth=False); ink([(44.4, 98.6), (45.6, 120)], (1, 1), smooth=False); a.fill(P((57.4, 88), (66.4, 105.4), (49.4, 116.8)).intersection(face), INK)
    # outline of the face
    ink([(24, 36), (17.2, 52), (18, 61), (14.6, 71), (15.8, 82)], (2, 2.2, 2)); ink([(17, 84.6), (18.4, 95), (20.6, 106), (25.6, 117), (35, 121.6), (46, 120), (67, 106.5), (73.6, 90), (74.4, 84)], (1.8, 2.2, 3, 2.6, 2.2))
    # hair, made of waves
    outer = spline([(21, 39), (16.4, 31), (18.6, 20), (30, 11.6), (47, 8), (65, 11.4), (79, 24), (85.2, 45), (82.6, 66)], 30); inner = spline([(26, 39.6), (31, 35.6), (39, 34), (48, 34.4), (57, 37.6), (65.4, 44.6), (70.4, 54), (72, 66)], 30)
    hair = Polygon(outer+inner[::-1]).buffer(0); a.fill(hair, INK); at = lambda c, u: np.array([np.interp(u, np.linspace(0, 1, len(c)), np.array(c)[:, k]) for k in (0, 1)]).T; n = 7; a.clip(hair.buffer(-.9).difference(disc(71, 75, 16.6)))
    for i in range(n):
        t = (i+.62)/n; u = np.linspace(.035+.3*t**1.4, 1, 420); q = at(outer, u)*(1-t)+at(inner, u)*t; sp = np.hypot(*(at(outer, u)-at(inner, u)).T)/n; l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None]
        q = q+np.c_[-d[:, 1], d[:, 0]]*(np.minimum(sp*.34, 1.1)*np.clip((1-u)/.34, .16, 1)*np.sin(l/1.22+.5*i))[:, None]; a.line(q, CREAM, .62)
    a.end()
    # headphone
    band = [(70.5, 64), (73.8, 45), (68.6, 26), (56.4, 13), (44, 7.9), (31, 10.4), (21.6, 18.6)]; a.fill(pen(band, (6.8, 6.8, 6.8, 6.4, 5.2, 3.2, 1.2), n=20), INK); a.fill(pen(band[:6], (3.7, 3.7, 3.7, 3.2, 2, .3), n=20), OCHRE)      # thinner and thinner: it turns behind the head
    a.fill(pen(cable, 3.3, smooth=False), INK); a.fill(pen(cable, 1.6, smooth=False), ROUGE); a.shape(affinity.rotate(box(73.6, 86, 78.6, 93.4), -10), OCHRE, 1.3)
    a.fill(disc(71, 75, 14), INK); a.fill(disc(71, 75, 12), OCHRE); a.line(smith(71, 75, 12, rot=180), INK, .55)

# ---------- the page
def draw():
    a = Art(); cuts = [cut(0, 104, 88, 128), cut(40, 0, 62, 120), cut(0, 30, 88, 96), cut(14, 100, 88, 4)]
    paint(a, PANEL, NAVY, cuts); paint(a, P((0, 0), (40, 0), (62, 120), (0, 104)), TEAL, cuts); paint(a, P((0, 104), (88, 128), (88, 170), (0, 170)), SAGE, cuts)
    a.clip(P((0, 0), (88, 0), (88, 128), (0, 104))); [a.line(disc(71, 75, r), CREAM, .32) for r in np.arange(17, 120, 4.6)]; a.end()
    # body
    body = Polygon([(-2, 156)]+spline([(0, 155), (16, 147), (38, 141)], 10)+[(80, 141)]+spline([(80, 141), (84, 142.4), (90, 146)], 8)+[(90, 299), (-2, 299)]).intersection(PANEL.buffer(.01)); lf, rt = body.intersection(P((-2, 100), (60, 100), (50, 299), (-2, 299))), body.intersection(P((60, 100), (90, 100), (90, 299), (50, 299)))
    a.fill(lf, CREAM); a.clip(lf); [a.line([(-6, y+7), (62, y-7)], INK, 3.4, cap="butt") for y in np.arange(140, 316, 8.4)]; a.end(); c2 = [cut(52, 170, 88, 236), cut(88, 150, 50, 262), cut(50, 250, 88, 288)]; paint(a, rt, ROUGE, c2); a.clip(rt); [a.line(q, CREAM, .28) for q in c2]; a.end()
    a.clip(PANEL); a.fill(pen([(-3, 156.4), (16, 147), (39, 140.6)], (2.4, 2)), INK); a.fill(pen([(79, 140.8), (84, 142.4), (92, 147)], 2), INK); a.line([(58, 141), (50, 300)], INK, 1.6); a.end()
    bz = lambda *p: [tuple((1-t)**3*np.array(p[0])+3*t*(1-t)**2*np.array(p[1])+3*t*t*(1-t)*np.array(p[2])+t**3*np.array(p[3])) for t in np.linspace(0, 1, 26)]
    cable = bz((76, 88), (81, 116), (84, 146), (106, 146))+bz((106, 146), (124, 146), (123, 130), (136.5, 130))[1:]+bz((136.5, 130), (148.5, 130), (151, 143), (151, 160))[1:]; man(a, cable)
    # synthesizer
    for q, s in ((P((26, 165), (33.5, 164.6), (32.5, 241.5), (25, 242)), 4), (P((184, 157.2), (190.6, 156.8), (193.4, 235), (186.6, 235.4)), 9)): a.fill(q, OCHRE); a.line(grain(q, 1.7, s, 91), "#b0751f", .4); a.line(q, INK, 1.4)
    a.shape(P((33.5, 167), (184, 159.2), (186, 197), (32.7, 203)), INK, 1.4)
    for x, y, r, an, c in ((51, 184.5, 9.6, -40, ROUGE), (71.5, 189.5, 5, -110, TEAL), (90, 182, 8, 215, OCHRE), (108.5, 187, 5, -60, CORAL), (128, 179.6, 10, -130, TEAL), (170.5, 178.5, 8.8, 230, ROUGE)): knob(a, x, y, r, an, CREAM, c, CREAM)
    for x, c in ((145.2, OCHRE), (151, CORAL), (156.8, SAGE)): a.shape(affinity.rotate(box(x-1.9, 182.6, x+1.9, 190.8), -2.6), c, .8, CREAM)
    keyboard(a, ((32.6, 203), (186, 197), (187, 233.5), (31.8, 239.5)), 15, 0, "white", INK, INK, 1.4)
    a.fill(disc(151, 171.4, 5), CREAM); a.fill(disc(151, 171.4, 3.5), INK); a.shape(box(148.4, 157.2, 153.6, 171.2), OCHRE, 1.3); [a.line([(148.3, y), (153.7, y)], INK, .7) for y in (160.4, 162.4, 164.4)]      # plug
    a.save("svg/couverture.svg")

if __name__ == "__main__": os.chdir(os.path.dirname(os.path.abspath(__file__))); draw()
