"""Kontrola: siatki, kolizje, montaż, przymiarka pudełek, stabilność."""
import glob, itertools
import trimesh
from model import *
kat = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ok = True
def chk(n, c, info=""):
    global ok; ok &= bool(c); print("OK  " if c else "BŁĄD", n, info)
for f in sorted(glob.glob(kat + "/stl/*.stl")):
    t = trimesh.load(f); chk(os.path.basename(f), t.is_watertight and max(t.extents) < 256, t.extents.round(1))
def V(a, b):
    r = a.intersect(b); return r.val().Volume() if r.solids().size() else 0.0
m = modul(); mods = [obroc(m, i) for i in range(4)]
k = klucz().translate((S/2, S/2, 0)); L = lambda zs: listwa().translate((TO, STOP_U, zs)); nogi = [noga().translate((x, 0, 0)) for x in NOGA_X]
for i, j in itertools.combinations(range(4), 2): chk(f"moduł {i}/{j}", V(mods[i], mods[j]) < .01)
chk("klucz/moduły", sum(V(k, q) for q in mods) < .01)
for zs in STOPY: chk(f"listwa z={zs}", V(L(zs), m) + V(L(zs), mods[1]) + V(L(zs), mods[3]) < .01)
chk("nóżki/moduły", sum(V(n, q) for n in nogi for q in mods) < .01)
chk("nóżki trzymają na boki i przód-tył", all(sum(V(n.translate(d), q) for q in mods) > 1 for n in nogi for d in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1))))
# same zamki (bez klucza) muszą blokować rozsunięcie sąsiadów w każdą stronę
for d in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0)): chk(f"zamek trzyma {d}", V(mods[1].translate(d), mods[0]) > 1)
for dz in (2, 40, 90):
    q = mods[3].translate((0,0,dz)); chk(f"wsuwanie z góry dz={dz}", V(q, mods[0]) + V(q, mods[2]) < .01)
    chk(f"wsuwanie klucza dz={dz}", sum(V(k.translate((0,0,-dz)), q) for q in mods) < .01)
for n, g, h, gr, zs in (("PS/Xbox", 135, 171.5, 14, STOPY[0]), ("Switch", 104, 170, 10, STOPY[1])):
    il = int(B // gr); bl = box(TO+.1, TO+.1+il*gr, TO+.1, TO+.1+h, zs-g, zs)
    chk(f"{n}: {il}/komorę ({4*il} razem), zapas {B-il*gr:.1f} mm", V(bl, m) + V(bl, mods[3]) + V(bl, L(zs)) + sum(V(bl, q) for q in nogi) < .25*g)
# --- stabilność: ile siły (N) na danej wysokości przewraca stojak do przodu
a = math.radians(KAT); PUSTY = 1.0   # kg, ostrożnie
def poziomo(y, z): return z*math.cos(a) + y*math.sin(a)     # + = do tyłu
kr_p = poziomo(-(NOGA_MIN + (NOGA_K-NOGA_P)*math.tan(a)), NOGA_P); kr_t = poziomo(-NOGA_MIN, NOGA_K)
def przypadek(n, komory, pull_y, min_n):
    mas = [(PUSTY, S/2, D/2)] + [(mg, y, z) for mg, y, z in komory]
    M = sum(q for q, *_ in mas); x = sum(q*poziomo(y, z) for q, y, z in mas)/M
    F = 9.81*M*(x-kr_p)/(pull_y+20)
    chk(f"stabilność: {n}", kr_p < x < kr_t and F > min_n, f"środek ciężkości {x-kr_p:.0f} mm od przodu, {kr_t-x:.0f} mm od tyłu; przewraca {F:.1f} N")
g = 1.3; zc = STOPY[0]-GL_DUZE/2; dol = TO+80; gora = S-TO-80
przypadek("pusty, ciągnięcie za górę", [], S, 1.5)
przypadek("gry tylko u góry, wyciąganie dolnej ze stosu (tarcie ok. 7,5 N)", [(g, gora, zc)], TO+A+T+10, 7.5)
przypadek("pełny, ciągnięcie za górę", [(g, y, zc) for y in (dol, dol, gora, gora)], S, 7.5)
print("WSZYSTKO OK" if ok else "SĄ BŁĘDY"); raise SystemExit(not ok)
