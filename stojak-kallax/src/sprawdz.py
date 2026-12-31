"""Kontrola: szczelność siatek, kolizje w złożeniu, kolizje przy wsuwaniu, przymiarka pudełek."""
import glob, os, itertools
import trimesh
from model import *
kat = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ok = True
def chk(n, c, info=""):
    global ok; ok &= bool(c); print("OK  " if c else "BŁĄD", n, info)
for f in sorted(glob.glob(kat + "/stl/*.stl")):
    t = trimesh.load(f); chk(os.path.basename(f), t.is_watertight and max(t.extents) < 256, t.extents.round(1))
m = modul(); mods = [obroc(m, i) for i in range(4)]
k = klucz().translate((S/2, S/2, 0))
def st(zs): return listwa().rotate((0,0,0),(1,0,0),0).translate((TO, STOP_U, zs))
V = lambda a, b: a.intersect(b).val().Volume() if a.intersect(b).solids().size() else 0.0
for i, j in itertools.combinations(range(4), 2): chk(f"moduł {i}/{j}", V(mods[i], mods[j]) < .01, f"{V(mods[i], mods[j]):.3f}")
chk("klucz/moduły", sum(V(k, q) for q in mods) < .01)
for zs in STOPY: chk(f"listwa z={zs}", V(st(zs), m) < .01)
kall = box(-50, S+50, -50, S+50, KOLNIERZ_Z, 390).cut(box(-.8, S+.8, -.8, S+.8, 0, 400))
chk("KALLAX", sum(V(kall, q) for q in mods) < .01)
# trzymanie: przesunięcie sąsiada na boki MUSI kolidować (puzzel + klucz trzymają)
for d in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0)): chk(f"klucz trzyma {d}", V(mods[0].translate(d), k)+V(mods[0].translate(d), mods[1])+V(mods[0].translate(d), mods[3]) > .5)
# wsuwanie modułu i klucza wzdłuż Z
for dz in (2, 40, 90):
    chk(f"wsuwanie dz={dz}", V(mods[1].translate((0,0,-dz)), mods[0]) + V(mods[1].translate((0,0,-dz)), mods[2]) + sum(V(k.translate((0,0,-dz)), q) for q in mods) < .01)
for n, g, h, gr, zs in (("PS/Xbox", 135, 171.5, 14, STOPY[0]), ("Switch", 104, 170, 10, STOPY[1])):
    il = int(B // gr)
    # pudełka od ścianki; dopuszczalny styk tylko z fazką 0,5 mm (narożniki pudełek są zaokrąglone)
    bl = box(TO+.1, TO+.1+il*gr, TO+.1, TO+.1+h, zs-g, zs)
    kol = V(bl, m) + V(bl, mods[3]) + V(bl, st(zs)); vf = 0.5**2/2*g*2
    chk(f"{n}: {il}/komorę ({il*4} razem), zapas {B-il*gr:.1f} mm", kol < vf, f"styk z fazkami {kol:.0f} mm3")
print("WSZYSTKO OK" if ok else "SĄ BŁĘDY"); raise SystemExit(not ok)
