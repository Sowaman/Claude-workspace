"""Wolnostojący stojak na gry "Wiatrak". Wymiary w mm.
Uruchom:  python src/model.py   (wymaga: pip install cadquery trimesh)
Oś Z = głębokość: z=0 przód (na stole drukarki), z=D tył."""
import math, os
import cadquery as cq

# ---- to możesz zmieniać -------------------------------------------------
A = 173.0        # długa strona komory: pudełko 171,5 + 1,5 luzu
B = 156.0        # krótka strona: 11 gier po 14 mm + 2 mm luzu
TO = 5.0         # ścianka zewnętrzna (sama niesie ciężar, nie ma szafki)
T = 4.0          # przegroda (półka)
D = 130.0        # głębokość
WYSTAJE = 15.0   # o tyle pudełko wystaje do przodu
GL_DUZE, GL_SWITCH = 135.0, 104.0
KAT = 5.0        # odchylenie do tyłu (stopnie)
C = 0.15         # luz łączeń na stronę (ciasno -> 0.2, luźno -> 0.1)
# --------------------------------------------------------------------------
W = TO + B + T
S = A + B + T + 2 * TO
OTW = S - 2 * W                  # otwór na klucz
TIP = TO + A - 0.1
ZN, ZH, ZL = 1.8, 2.9, 3.4       # zamek w ściance: szyjka, głowa, długość
RAIL_N, RAIL_H, RAIL_Z = 3.0, 5.0, 2.2
STOP_U, STOP_W, STOP_GR = 90.0, 10.0, 7.0
STOPY = [GL_DUZE - WYSTAJE, GL_SWITCH - WYSTAJE]
CZOP = 3.0
GNIAZDO = (22, 56)
OKNO_S = 17.0                    # środek gniazda nóżki od narożnika
NOGA_W, NOGA_P, NOGA_K, NOGA_MIN = 28.0, -22.0, 138.0, 6.0
NOGA_X = [OKNO_S, W - T - 8, S - OKNO_S]  # środki nóżek: boki i pod przegrodą


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def poly(pts, h):
    return cq.Workplane("XY").polyline(pts).close().extrude(h)


def okno(m, z0, z1):
    return [(m - 4, z0), (m + 4, z0), (m + 4, z1 - 4), (m, z1), (m - 4, z1 - 4)]


def ogon(n, h, z, dl):
    """Jaskółczy ogon wzdłuż Z, wystaje w +X od x=0."""
    return poly([(-0.5, -n / 2), (0, -n / 2), (z, -h / 2), (z, h / 2), (0, n / 2), (-0.5, n / 2)], dl)


def modul():
    m = box(0, W, 0, TO, 0, D).union(box(0, TO, 0, TIP, 0, D))
    m = m.edges("|Z and <X and <Y").fillet(4)
    m = m.union(box(W - T, W, 0, TIP, 0, D))
    for x, s in ((TO, 1), (W - T, -1)):
        m = m.union(poly([(x, TO), (x + s * 0.5, TO), (x, TO + 0.5)], D))
    # zamek: gniazdo w końcu podstawy, wypust na końcu ramienia
    g = ogon(ZN + 2 * C, ZH + 2 * C, ZL + C, D).rotate((0, 0, 0), (0, 0, 1), 180).translate((W, TO / 2, 0))
    m = m.cut(g)
    m = m.union(ogon(ZN, ZH, ZL, D).rotate((0, 0, 0), (0, 0, 1), 90).translate((TO / 2, TIP, 0)))
    # szyna pod klucz
    m = m.union(ogon(RAIL_N, RAIL_H, RAIL_Z, D).translate((W, S / 2, 0)))
    for zs in STOPY:
        z0 = zs + STOP_GR / 2 - 2.2
        m = m.cut(box(-1, TO + 1, STOP_U - 4.2, STOP_U + 4.2, z0, z0 + 4.4))
        m = m.cut(box(W - T - 1, W + 1, STOP_U - 4.2, STOP_U + 4.2, z0, z0 + 4.4))
    # gniazda na czopy nóżek (węższe niż pudełko Switch, więc nic w nie nie wpadnie)
    # więcej okienek NIE oszczędza filamentu: każde dokłada pełne ścianki i ok. 3 h druku na moduł
    for u in (OKNO_S, W - T - 8):
        m = m.cut(cq.Workplane("XZ").polyline(okno(u, *GNIAZDO)).close().extrude(-TO - 1.5).translate((0, -1, 0)))
    m = m.cut(cq.Workplane("YZ").polyline(okno(OKNO_S, *GNIAZDO)).close().extrude(TO + 1.5).translate((-1, 0, 0)))
    return m.clean()


def klucz(dl=D - 4):
    g = OTW / 2 - C
    k = box(-g, g, -g, g, 0, dl)
    for i in range(4):
        r = ogon(RAIL_N + 2 * C, RAIL_H + 2 * C, RAIL_Z + C, dl).translate((-OTW / 2, 0, 0))
        k = k.cut(r.rotate((0, 0, 0), (0, 0, 1), 90 * i))
    q = OTW / 2 + T - 0.4
    cap = box(-q, q, -q, q, -2.4, 0).edges("|Z").fillet(3).faces("<Z").chamfer(0.6)
    return cap.union(k)


def listwa():
    """Symetryczna, więc nie da się włożyć odwrotnie."""
    p = box(0.3, B - 0.3, -STOP_W / 2, STOP_W / 2, 0, STOP_GR)
    z0 = STOP_GR / 2 - 2
    return p.union(box(-CZOP, 1, -4, 4, z0, z0 + 4)).union(box(B - 1, B + CZOP, -4, 4, z0, z0 + 4))


def noga():
    """W układzie stojaka: x szerokość (środek 0), y góra (0 = spód stojaka), z głębokość."""
    t = math.tan(math.radians(KAT))
    dol = lambda z: -(NOGA_MIN + (NOGA_K - z) * t)
    p = [(dol(NOGA_P), NOGA_P), (dol(NOGA_P) + 6, NOGA_P), (4, -3.5), (4, -0.3), (0, -0.3), (0, D + 0.3),
         (10, D + 0.3), (10, D + 3.5), (0, NOGA_K), (dol(NOGA_K), NOGA_K)]
    n = cq.Workplane("YZ").polyline(p).close().extrude(NOGA_W / 2, both=True)
    czop = box(-3.7, 3.7, -1, 3.5, 24, 50).faces(">Y").chamfer(0.8)
    return n.union(czop)


def noga_druk():
    """Spodem na stole, bez podpór."""
    n = noga().rotate((0, 0, 0), (1, 0, 0), 90 + KAT)
    return n.translate((0, 0, -n.val().BoundingBox().zmin))


def test_spasowania(h=15):
    m = modul()
    a = m.intersect(box(W - 22, W + 5, -1, 14, 0, h)).translate((-(W - 22), 0, 0))
    b = m.intersect(box(-1, 14, TIP - 22, TIP + 5, 0, h)).translate((35, -(TIP - 22), 0))
    r = m.intersect(box(W - T, W + 5, S / 2 - 8, S / 2 + 8, 0, h)).translate((-(W - T) + 55, -(S / 2 - 8), 0))
    return a.union(b).union(r).union(klucz(h).translate((80, 12, 2.4)))


def obroc(o, i):
    return o.rotate((S / 2, S / 2, 0), (S / 2, S / 2, 1), 90 * i)


if __name__ == "__main__":
    kat = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    print(f"S={S:.1f} W={W:.1f} otwór klucza={OTW:.1f}")
    for n, o in {"00_test_spasowania": test_spasowania(), "01_modul_x4": modul(), "02_klucz_x1": klucz().translate((0, 0, 2.4)),
                 "03_listwa_oporowa_x4": listwa(), "04_nozka_x3": noga_druk()}.items():
        cq.exporters.export(o, f"{kat}/stl/{n}.stl", tolerance=0.02, angularTolerance=0.1)
        cq.exporters.export(o, f"{kat}/step/{n}.step")
        bb = o.val().BoundingBox()
        print(n, f"{bb.xlen:.1f}x{bb.ylen:.1f}x{bb.zlen:.1f}", f"{o.val().Volume()/1000:.1f} cm3", "bryły:", o.solids().size())
