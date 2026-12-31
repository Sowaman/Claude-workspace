"""Wkładka "Wiatrak" na gry do IKEA KALLAX. Wymiary w mm.
Uruchom:  python src/model.py   (wymaga: pip install cadquery trimesh)
Oś Z = głębokość: z=0 to przód (na stole drukarki), z=D to tył."""
import os
import cadquery as cq

# ---- to możesz zmieniać -------------------------------------------------
OTWOR = 335.0     # najmniejszy spodziewany otwór KALLAX (IKEA: ok. 336)
LUZ_KALLAX = 1.6  # łączny luz wkładki w otworze
A = 173.0         # długa strona komory: pudełko 171,5 + 1,5 luzu
TO = 2.4          # ścianka zewnętrzna
T = 4.0           # przegroda (półka)
D = 130.0         # głębokość modułu
KOLNIERZ = 7.5    # kołnierz zachodzący na krawędź szafki
KOLNIERZ_Z = 3.0
WYSTAJE = 15.0    # o tyle pudełko wystaje do przodu, żeby było za co złapać
GL_DUZE, GL_SWITCH = 135.0, 104.0
C = 0.15          # luz łączeń na stronę (ciasno -> 0.2, luźno -> 0.1)
# --------------------------------------------------------------------------
S = OTWOR - LUZ_KALLAX            # bok wkładki
B = S - A - T - 2 * TO            # krótka strona komory
W = TO + B + T                    # szerokość modułu
OTW = S - 2 * W                   # środkowy otwór na klucz
TIP = TO + A - 0.1                # koniec ramion
LIP, LIP_T = 3.0, 1.1
RAIL_N, RAIL_H, RAIL_Z = 4.0, 7.0, 3.0   # szyna: szyjka, głowa, wysokość
KC, KN, KR, KL = -KOLNIERZ / 2, 3.0, 2.6, 4.0  # puzzel w kołnierzu
STOP_U, STOP_W, STOP_GR = 90.0, 10.0, 7.0
STOPY = [GL_DUZE - WYSTAJE, GL_SWITCH - WYSTAJE]  # z przodu listwy oporowej


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def poly(pts, h):
    return cq.Workplane("XY").polyline(pts).close().extrude(h)


def okno(u0, u1, z0, z1):
    """Okienko w płaszczyźnie (u,z) z daszkiem 45 st. - drukuje się bez podpór."""
    m = (u0 + u1) / 2
    return [(u0, z0), (u1, z0), (u1, z1 - (u1 - m)), (m, z1), (u0, z1 - (u1 - m))]


def szyna(n, h, z, dl):
    """Jaskółczy ogon wzdłuż Z, wystaje w +X od x=0, wyśrodkowany w y=0."""
    return poly([(-0.5, -n / 2), (0, -n / 2), (z, -h / 2), (z, h / 2), (0, n / 2), (-0.5, n / 2)], dl)


def modul():
    m = box(0, W, 0, TO, 0, D)
    m = m.union(box(0, TO, 0, TIP, 0, D)).union(box(W - T, W, 0, TIP, 0, D))
    # kołnierz
    k = box(-KOLNIERZ, W, -KOLNIERZ, TO, 0, KOLNIERZ_Z).union(box(-KOLNIERZ, TO, -KOLNIERZ, TIP, 0, KOLNIERZ_Z))
    k = k.edges("|Z and <X and <Y").fillet(4)
    m = m.union(k)
    # wzmocnienie narożników wewnątrz
    for x, s in ((TO, 1), (W - T, -1)):
        m = m.union(poly([(x, TO), (x + s * 0.5, TO), (x, TO + 0.5)], D))
    # zakładka ustalająca sąsiedni moduł + wycięcie pod nią na końcu ramienia
    m = m.union(box(W - 0.5, W + LIP, TO - LIP_T, TO, 0, D))
    m = m.cut(box(TO - LIP_T - C, TO + 1, TIP - LIP - 0.2, TIP + 1, 0, D))
    # puzzel w kołnierzu: gniazdo przy x=W, wypust na końcu lewego ramienia
    gn = box(W - KL, W + 1, KC - KN / 2 - C, KC + KN / 2 + C, 0, KOLNIERZ_Z).union(
        cq.Workplane("XY").center(W - KL, KC).circle(KR + C).extrude(KOLNIERZ_Z))
    m = m.cut(gn)
    m = m.union(box(KC - KN / 2, KC + KN / 2, TIP - 1, TIP + KL, 0, KOLNIERZ_Z)).union(
        cq.Workplane("XY").center(KC, TIP + KL).circle(KR).extrude(KOLNIERZ_Z))
    # szyna pod klucz środkowy
    m = m.union(szyna(RAIL_N, RAIL_H, RAIL_Z, D).translate((W, S / 2, 0)))
    # gniazda listwy oporowej (dwie głębokości)
    for zs in STOPY:
        z0 = zs + STOP_GR / 2 - 2.2
        m = m.cut(box(-1, TO + 1, STOP_U - 4.2, STOP_U + 4.2, z0, z0 + 4.4))
        m = m.cut(box(W - T - 1, W + 1, STOP_U - 4.2, STOP_U + 4.2, z0, z0 + 4.4))
    # okienka 8 mm: węższe niż pudełko Switch, więc nic w nie nie wpadnie
    for z0, z1 in ((20, 58), (74, 112)):
        for i in range(8):
            u = TO + 12 + i * 17
            if u + 8 < W - T - 8:
                c = cq.Workplane("XZ").polyline(okno(u, u + 8, z0, z1)).close().extrude(-TO - 2).translate((0, -1, 0))
                m = m.cut(c)
        for i in range(9):
            u = TO + 12 + i * 17
            if u + 8 < TIP - 8 and not (u - 9 < STOP_U < u + 17):
                c = cq.Workplane("YZ").polyline(okno(u, u + 8, z0, z1)).close().extrude(TO + 2).translate((-1, 0, 0))
                m = m.cut(c)
    return m.clean()


def klucz(dl=D - 4):
    """Klucz środkowy: spina 4 przegrody naraz. Drukować płytką w dół."""
    g = OTW / 2 - C
    k = box(-g, g, -g, g, 0, dl)
    for i in range(4):
        r = szyna(RAIL_N + 2 * C, RAIL_H + 2 * C, RAIL_Z + C, dl).translate((-OTW / 2, 0, 0))
        k = k.cut(r.rotate((0, 0, 0), (0, 0, 1), 90 * i))
    k = k.faces(">Z").chamfer(0.6)
    q = OTW / 2 + T - 0.4
    cap = box(-q, q, -q, q, -2.4, 0).edges("|Z").fillet(3).faces("<Z").chamfer(0.6)
    return cap.union(k)


def listwa():
    """Listwa oporowa: lokalnie x wzdłuż komory, y szerokość, z grubość."""
    p = box(0.3, B - 0.3, -STOP_W / 2, STOP_W / 2, 0, STOP_GR)
    z0 = STOP_GR / 2 - 2
    p = p.union(box(-TO + 0.4, 1, -4, 4, z0, z0 + 4)).union(box(B - 1, B + T - 0.8, -4, 4, z0, z0 + 4))
    return p


def test_spasowania():
    """Dwa wycinki łączeń + krótki klucz, 15 mm wysokości."""
    m = modul()
    h = 15
    a = m.intersect(box(W - 22, W + 10, -10, 12, 0, h))
    b = m.intersect(box(-10, 12, TIP - 22, TIP + 10, 0, h))
    r = m.intersect(box(W - T, W + 10, S / 2 - 8, S / 2 + 8, 0, h))
    return {"a": a.translate((-(W - 22), 10, 0)), "b": b.translate((50, -(TIP - 22), 0)),
            "szyna": r.translate((-(W - T) + 75, -(S / 2 - 8), 0)),
            "klucz": klucz(h).translate((110, 15, 2.4))}


def obroc(o, i):
    return o.rotate((S / 2, S / 2, 0), (S / 2, S / 2, 1), 90 * i)


if __name__ == "__main__":
    kat = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    print(f"S={S:.1f} A={A} B={B:.1f} W={W:.1f} otwór klucza={OTW:.1f}")
    li = listwa()
    t = test_spasowania()
    tt = t["a"].union(t["b"]).union(t["szyna"]).union(t["klucz"])
    m, k = modul(), klucz()
    for n, o in {"01_modul_x4": m, "02_klucz_x1": k.translate((0, 0, 2.4)),
                 "03_listwa_oporowa_x4": li, "00_test_spasowania": tt}.items():
        cq.exporters.export(o, f"{kat}/stl/{n}.stl", tolerance=0.02, angularTolerance=0.1)
        cq.exporters.export(o, f"{kat}/step/{n}.step")
        bb = o.val().BoundingBox()
        print(n, f"{bb.xlen:.1f}x{bb.ylen:.1f}x{bb.zlen:.1f}", f"{o.val().Volume()/1000:.1f} cm3", "bryły:", o.solids().size())
