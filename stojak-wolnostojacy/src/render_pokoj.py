"""Rendery w pokoju gracza.  python src/render_pokoj.py KATALOG_NA_TEKSTURY [wieczor zblizenie dzien] [--podglad]
Czcionki (OFL, Google Fonts) mają leżeć w KATALOG/fonts. Tytuły gier i grafiki są zmyślone."""
import colorsys, glob, math, os, random, sys
import bpy
import bmesh
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import render as R
from render import box, Tr, C4, PRZOD, PODL, S, TO, T, W, A
KT = sys.argv[1]; PODGLAD = "--podglad" in sys.argv
TYT = """KOSMICZNY RAJD;MIASTO CIENI;OSTATNI ZAMEK;TURBO LIGA 7;WYSPA MGIEŁ;NEONOWY ŚWIT;KRONIKI PÓŁNOCY;ZŁOTA FALA;PIXEL FARMA;STREFA ZERO;MECHANICZNE SERCE;LEŚNY DUCH
GRAND TOR;CICHY PORT;SMOCZA PRZEŁĘCZ;ŻELAZNY KURS;NOCNY PATROL;OSTRZE BURZY;PUSTY HORYZONT;KRÓL ULICY;GŁĘBIA II;ORBITA 9;CZARNY SZLAK;WILCZY KSIĘŻYC
SZTORM;AKADEMIA MAGII;DROGA POPIOŁU;SKATE ZONE;BASTION;RYCERZE ŚWITU;ECHO;ZAGINIONY LĄD;DRIFT KLUB;SAMOTNY STRZELEC;MAŁY ROBOT;KOCI DETEKTYW;PODNIEBNI
WIELKA UCIECZKA;TAJEMNICA WIEŻY;ARENA MISTRZÓW;LODOWA KORONA;SUPER KULKI;DŻUNGLA 64;RAKIETA;POLE BITWY X;SZEPT;BIEG PO SKARB;DUCHY I MIECZE""".replace("\n", ";").split(";")
KOLOR = dict(P=(.008, .05, .36), X=(.02, .22, .025), S=(.55, .008, .012))


def grzbiet(i):
    p = f"{KT}/grzbiet{i}.png"
    if os.path.exists(p): return p
    r = random.Random(i * 7 + 3); w, h = 1500, 112; h0 = r.random()
    c1 = colorsys.hsv_to_rgb(h0, r.uniform(.5, .95), r.uniform(.12, .75)); c2 = colorsys.hsv_to_rgb((h0 + r.uniform(.05, .3)) % 1, r.uniform(.4, .95), r.uniform(.1, .9))
    im = Image.new("RGB", (w, h)); px = im.load()
    for x in range(w):
        k = x / w
        for y in range(h): px[x, y] = tuple(int(255 * (a + (b - a) * k)) for a, b in zip(c1, c2))
    d = ImageDraw.Draw(im, "RGBA"); s = r.randrange(4)
    for _ in range(26):
        x = r.randrange(w); a = r.randrange(18, 60); q = r.choice([(255, 255, 255, a), (0, 0, 0, a)])
        if s == 0: d.polygon([(x, h), (x + r.randrange(40, 200), 0), (x + r.randrange(200, 320), h)], fill=q)
        elif s == 1: z = r.randrange(8, 70); d.ellipse([x, r.randrange(-30, h), x + z, r.randrange(h, h + 60)], fill=q)
        elif s == 2: d.rectangle([x, r.randrange(h), x + r.randrange(20, 160), h], fill=q)
        else: d.line([(x, 0), (x - 90, h)], fill=q, width=r.randrange(3, 22))
    f = ImageFont.truetype(r.choice(sorted(glob.glob(f"{KT}/fonts/*.ttf"))), 200); t = TYT[i % len(TYT)]
    b = f.getbbox(t); k = min(66 / (b[3] - b[1]), 900 / (b[2] - b[0])); f = f.font_variant(size=int(200 * k)); b = f.getbbox(t)
    x, y = (w - b[2] + b[0]) / 2 + 40, (h - b[3] + b[1]) / 2 - b[1]
    d.text((x + 3, y + 4), t, font=f, fill=(0, 0, 0, 170)); d.text((x, y), t, font=f, fill=r.choice([(255, 255, 255), (255, 232, 170), (255, 255, 255), (190, 240, 255)]))
    d.rounded_rectangle([w - 120, 26, w - 40, h - 26], 10, fill=(240, 240, 240, 225)); d.text((w - 80, h / 2), str(r.choice([7, 12, 16, 18])), font=f.font_variant(size=40), fill=(20, 20, 20), anchor="mm")
    im.save(p); return p


def ekran():
    p = f"{KT}/ekran.png"; w, h = 1600, 900; im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im); r = random.Random(5)
    for y in range(h):
        k = min(1, y / 620); d.line([(0, y), (w, y)], fill=(int(24 + 225 * k ** 1.6), int(30 + 110 * k ** 1.5), int(88 + 30 * k)))
    for _ in range(150): x, y = r.randrange(w), r.randrange(330); d.point((x, y), fill=(255, 255, 255))
    g = Image.new("RGB", (w, h)); ImageDraw.Draw(g).ellipse([960, 330, 1200, 570], fill=(255, 215, 150)); g = g.filter(ImageFilter.GaussianBlur(5))
    im = Image.composite(g, im, g.convert("L").point(lambda v: min(255, v * 2))); d = ImageDraw.Draw(im)
    for j, (b, am, c) in enumerate(((560, 150, (120, 62, 104)), (660, 130, (70, 38, 82)), (770, 90, (30, 20, 50)))):
        ph = [r.uniform(0, 6) for _ in range(4)]
        d.polygon([(0, h)] + [(x, b - am * abs(math.sin(x / 190 + ph[0]) * .6 + math.sin(x / 71 + ph[1]) * .3 + math.sin(x / 23 + ph[2]) * .08)) for x in range(0, w + 8, 8)] + [(w, h)], fill=c)
    d.rounded_rectangle([50, 45, 380, 72], 12, fill=(25, 20, 40)); d.rounded_rectangle([54, 49, 300, 68], 9, fill=(110, 230, 90))
    im.save(p); return p


# ---------- materiały ----------
def nowy(n):
    if n in R._m: return R._m[n], None, None
    m = bpy.data.materials.new(n); m.use_nodes = True; R._m[n] = m
    return m, m.node_tree, m.node_tree.nodes["Principled BSDF"]
def szum(nt, skala, detal=4, uklad="Object"):
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = skala
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1; n.inputs["Detail"].default_value = detal
    nt.links.new(tc.outputs[uklad], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs[0]); return n.outputs[0]
def relief(nt, b, wyj, sila, odl):
    q = nt.nodes.new("ShaderNodeBump"); q.inputs["Strength"].default_value = sila; q.inputs["Distance"].default_value = odl
    nt.links.new(wyj, q.inputs["Height"]); nt.links.new(q.outputs[0], b.inputs["Normal"])
def rampa(nt, wyj, cel, *st):
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    while len(e) < len(st): e.new(.5)
    for q, (p, c) in zip(e, st): q.position = p; q.color = (*c, 1)
    nt.links.new(wyj, r.inputs[0]); nt.links.new(r.outputs[0], cel)
def petg(n):
    """Boki: poziome warstwy druku i lekki połysk."""
    m, nt, b = nowy("petg_" + n)
    if nt:
        c = {"czarny": (.014, .014, .016), "bialy": (.78, .78, .75), "zielony": (.10, .86, .03), "przezr": (.9, .95, .96)}[n]
        b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .33; b.inputs["Coat Weight"].default_value = .15
        if n == "zielony": b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = .06
        relief(nt, b, szum(nt, (.01, .01, 1.6), 2), .22, .004)
    return m
def pei(n):
    """Przód: drobne ziarno płyty PEI."""
    m, nt, b = nowy("pei_" + n)
    if nt:
        s = petg(n).node_tree.nodes["Principled BSDF"]
        for k in ("Base Color", "Emission Color", "Emission Strength"): b.inputs[k].default_value = s.inputs[k].default_value
        b.inputs["Roughness"].default_value = .55; relief(nt, b, szum(nt, (2.2, 2.2, 2.2), 2), .3, .004)
    return m
def drewno(n, c1, c2, c3, r=.4, skala=(.35, 9, 9)):
    m, nt, b = nowy(n)
    if nt:
        w = szum(nt, skala, 8); rampa(nt, w, b.inputs["Base Color"], (.3, c1), (.5, c2), (.72, c3)); b.inputs["Roughness"].default_value = r; relief(nt, b, w, .12, .01)
    return m
def gladki(n, c, r=.5, em=0, metal=0, coat=0):
    m, nt, b = nowy(n)
    if nt:
        b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
        if em: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = em
    return m
def tynk(c):
    m, nt, b = nowy("tynk")
    if nt: b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .92; relief(nt, b, szum(nt, (9, 9, 9), 8), .18, .02)
    return m
def obrazek(n, plik, em=0, r=.3, coat=0):
    m, nt, b = nowy(n)
    if nt:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(plik); t.extension = "EXTEND"
        nt.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = r; b.inputs["Coat Weight"].default_value = coat
        if em: nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = em
    return m
def plat(M, p0, u, v, m):
    me = bpy.data.meshes.new("p"); p0, u, v = map(Vector, (p0, u, v)); me.from_pydata([p0, p0 + u, p0 + u + v, p0 + v], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for l, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = c
    o = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(o); me.materials.append(m); o.matrix_world = M; return o


# ---------- gry i stojak ----------
def gra(M4, i, x, y, t, h, g, zs, k, nr):
    M = M4 @ C4(i) @ Tr(x, y, zs - g)
    box(M, .12, t - .12, 0, h, 0, g, gladki("pudlo" + k, KOLOR[k], .16, coat=.6), 1.0)
    m = obrazek(f"grz{nr}", grzbiet(nr), r=.22, coat=.8); a, b = .9, t - .9
    if i in (0, 3): plat(M, (b, h - 5, -.06), (0, -(h - 8), 0), (-(b - a), 0, 0), m)
    else: plat(M, (a, 5, -.06), (0, h - 8, 0), (b - a, 0, 0), m)
def gry(M4, uklad, ile, baza=0):
    nr = baza; rr = random.Random(2)
    for i, k in enumerate(uklad):
        t, h, g, zs = (10, 170, 104, 89) if k == "S" else (14, 171.5, 135, 120)
        for j in range(ile[i]):
            x = W - T - .2 - (j + 1) * (t + .03) if i == 3 else TO + .1 + j * (t + .03)
            gra(M4, i, x, TO + A - h - .05 if i == 2 else TO + .05, t, h, g, zs - rr.uniform(0, 1.6), k, nr); nr += 1
def stojak(M4, kol, uklad):
    R.fil = petg
    o0 = set(bpy.data.objects); R.stojak(M4, kol, "zielony", uklad=uklad)
    for o in set(bpy.data.objects) - o0:
        if o.type == "MESH" and len(o.data.materials) == 2: o.data.materials[1] = pei("zielony")
        d = o.modifiers.new("f", "BEVEL"); d.width = .35; d.segments = 2; d.limit_method = "ANGLE"; d.angle_limit = math.radians(60)


# ---------- rekwizyty (1 jednostka = 10 cm) ----------
def bryla(rodzaj, m, loc, sk=(1, 1, 1), rot=(0, 0, 0), **k):
    getattr(bpy.ops.mesh, f"primitive_{rodzaj}_add")(location=loc, rotation=rot, **k); o = bpy.context.object; o.scale = sk; o.data.materials.append(m)
    for f in o.data.polygons: f.use_smooth = True
    if rodzaj == "cylinder": d = o.modifiers.new("b", "BEVEL"); d.width = .02; d.segments = 3; d.limit_method = "ANGLE"
    return o
def pad(x, y, z, kat, kol):
    me = bpy.data.meshes.new("pad"); bm = bmesh.new()
    def kula(ex, ey, ez, sx, sy, sz): bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1, matrix=Tr(ex, ey, ez) @ Matrix.Diagonal((sx, sy, sz, 1)))
    for q in range(-6, 7): kula(q * .085, .10, .25, .30, .34, .17)          # korpus
    for st in (-1, 1):
        for q in range(9): k = q / 8; kula(st * (.52 + .24 * k), .02 - .62 * k, .25 - .05 * k, .27 - .07 * k, .27 - .06 * k, .185 - .03 * k)  # uchwyty
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("pad", me); bpy.context.collection.objects.link(o)
    d = o.modifiers.new("r", "REMESH"); d.mode = "VOXEL"; d.voxel_size = .018; d.use_smooth_shade = True
    d = o.modifiers.new("s", "SMOOTH"); d.factor = .5; d.iterations = 25
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; me.materials.append(gladki("pad", kol, .42))
    zm = [v.co.z for v in me.vertices]; root = o; M = Tr(x, y, z) @ Matrix.Rotation(kat, 4, "Z")
    top = lambda px, py: max([v.co.z for v in me.vertices if (v.co.x - px) ** 2 + (v.co.y - py) ** 2 < .006] or [max(zm)])
    root.matrix_world = M @ Tr(0, 0, -min(zm)); d = -min(zm); cz = gladki("guma", (.02, .02, .022), .6)
    for px, py in ((-.55, .2), (.27, -.08)):
        q = top(px, py) + d; bryla("cylinder", cz, M @ Vector((px, py, q + .03)), radius=.07, depth=.14); bryla("cylinder", cz, M @ Vector((px, py, q + .11)), radius=.115, depth=.045)
    for n, (dx, dy) in enumerate(((0, .11), (0, -.11), (.11, 0), (-.11, 0))):
        q = top(.55 + dx, .2 + dy) + d; bryla("cylinder", gladki(f"guz{n}", [(.8, .6, .1), (.1, .6, .3), (.7, .1, .1), (.1, .3, .8)][n], .3), M @ Vector((.55 + dx, .2 + dy, q)), radius=.048, depth=.06)
    q = top(-.27, -.08) + d
    for sx, sy in ((.13, .042), (.042, .13)): bryla("cube", cz, M @ Vector((-.27, -.08, q)), (sx, sy, .03), (0, 0, kat), size=1.0).scale = (sx * 2, sy * 2, .06)
def lampa(x, y, z, moc, r=.75):
    bryla("cylinder", gladki("podst", (.45, .30, .14), .35, metal=1), (x, y, z + .08), radius=.42, depth=.16)
    bryla("uv_sphere", gladki("klosz", (1, .62, .30), .5, em=moc), (x, y, z + .12 + r), radius=r, segments=48, ring_count=24)
def roslina(x, y, z, sk=1, ziarno=1):
    r = random.Random(ziarno); bryla("cone", gladki("donica", (.62, .58, .53), .7), (x, y, z + .5 * sk), radius1=.42 * sk, radius2=.6 * sk, depth=1.0 * sk, vertices=48)
    li, nt, b = nowy("lisc")
    if nt: b.inputs["Roughness"].default_value = .38; rampa(nt, szum(nt, (3, 3, 3)), b.inputs["Base Color"], (.35, (.01, .07, .015)), (.65, (.04, .18, .03)))
    for q in range(34):
        a = q * 2.4; h = r.uniform(1.3, 2.9) * sk; od = r.uniform(.5, 1.35) * sk; v, f = [], []
        for s in range(13):
            t = s / 12; p = Vector((math.cos(a) * od * t ** 1.5, math.sin(a) * od * t ** 1.5, h * (t - .28 * t ** 3 * (od / sk)))); w = .16 * sk * math.sin(math.pi * min(1, .12 + t * .88)) ** .8
            bok = Vector((-math.sin(a), math.cos(a), 0)) * w; v += [p - bok + Vector((0, 0, w * .35)), p, p + bok + Vector((0, 0, w * .35))]
            if s: n = 3 * s; f += [(n - 3, n - 2, n + 1, n), (n - 2, n - 1, n + 2, n + 1)]
        me = bpy.data.meshes.new("l"); me.from_pydata(v, [], f); me.materials.append(li); o = bpy.data.objects.new("l", me); bpy.context.collection.objects.link(o); o.location = (x, y, z + .95 * sk)
        for pl in me.polygons: pl.use_smooth = True
def tv(x, y, z, w=9.6):
    h = w * 9 / 16; cz = gladki("tv", (.01, .01, .012), .3); I = Matrix()
    box(I, x, x + w, y, y + .35, z + .75, z + .95 + h, cz, .05); plat(I, (x + .08, y - .005, z + .87), (w - .16, 0, 0), (0, 0, h - .04), obrazek("ekran", ekran(), em=1.6, r=.12))
    for q in (.2, .8): box(I, x + w * q - .5, x + w * q + .5, y - .6, y + .8, z, z + .06, cz, .02); box(I, x + w * q - .08, x + w * q + .08, y + .08, y + .28, z, z + .8, cz)
def plakat(x, z, w, h, ziarno, y):
    p = f"{KT}/plakat{ziarno}.png"; r = random.Random(ziarno); im = Image.new("RGB", (600, 840), (232, 222, 200)); d = ImageDraw.Draw(im)
    pal = [(214, 84, 52), (240, 170, 60), (38, 84, 98), (24, 40, 60)]
    if ziarno % 2:
        d.ellipse([140, 130, 460, 450], fill=pal[0])
        for q in range(4): d.polygon([(0, 840)] + [(X, 480 + 80 * q + 40 * math.sin(X / 90 + q * 2)) for X in range(0, 601, 10)] + [(600, 840)], fill=pal[(q + 1) % 4])
    else:
        for a in range(6):
            for b in range(8):
                X, Y = 30 + a * 90, 60 + b * 90; c = r.choice(pal); s = r.randrange(3)
                if s == 0: d.rectangle([X, Y, X + 84, Y + 84], fill=c)
                elif s == 1: d.pieslice([X, Y - 84, X + 168, Y + 84], 90, 180, fill=c)
                else: d.ellipse([X, Y, X + 84, Y + 84], fill=c)
    im.save(p); I = Matrix(); box(I, x - .12, x + w + .12, y - .18, y, z - .12, z + h + .12, gladki("rama", (.03, .025, .02), .4), .03); plat(I, (x, y - .185, z), (w, 0, 0), (0, 0, h), obrazek(f"pl{ziarno}", p, r=.5))
def swiatlo(loc, cel, e, sz, c=(1, 1, 1)):
    l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.size = sz; l.color = c; o = bpy.data.objects.new("l", l); bpy.context.collection.objects.link(o)
    o.visible_glossy = loc[0] < 0  # bez odbicia lampy w ekranie
    o.location = loc; o.rotation_euler = (Vector(cel) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
def mebel(m, x0=-5, x1=16, y0=-2.6, y1=3.0, front=None):
    I = Matrix(); f = front or m; box(I, x0, x1, y0, y1, PODL - .3, PODL, m, .04); box(I, x0 + .1, x1 - .1, y0 + .25, y1, PODL - 4, PODL - .3, gladki("cien", (.01, .01, .01), .9))
    n = 4; s = (x1 - x0 - .2) / n
    for q in range(n): box(I, x0 + .1 + q * s + .03, x0 + .1 + (q + 1) * s - .03, y0 + .12, y0 + .3, PODL - 3.95, PODL - .36, f, .03)
def pokoj(c_sciany, y=3.4):
    I = Matrix(); box(I, -40, 60, y, y + .3, PODL - 5, 30, tynk(c_sciany)); box(I, -40, 60, -60, y, PODL - 5.2, PODL - 5, drewno("podloga", (.10, .055, .03), (.17, .095, .05), (.24, .14, .08), .45, (.25, 2.5, 2.5)))
def ujecie(n, skad, cel, ogn, ostrosc, f, exp, tlo, w=1920, h=1280):
    s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.samples = 48 if PODGLAD else 160; c.adaptive_threshold = .05 if PODGLAD else .012; c.use_denoising = True; c.max_bounces = 8; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = exp
    wo = bpy.data.worlds.new("w"); s.world = wo; wo.use_nodes = True; b = wo.node_tree.nodes["Background"]; b.inputs[0].default_value = (*tlo[:3], 1); b.inputs[1].default_value = tlo[3]
    ca = bpy.data.cameras.new("c"); ca.lens = ogn; o = bpy.data.objects.new("c", ca); bpy.context.collection.objects.link(o); o.location = skad; o.rotation_euler = (Vector(cel) - Vector(skad)).to_track_quat("-Z", "Y").to_euler(); s.camera = o
    ca.dof.use_dof = True; ca.dof.focus_distance = (Vector(ostrosc) - Vector(skad)).length; ca.dof.aperture_fstop = f
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.resolution_percentage = 40 if PODGLAD else 100
    s.render.filepath = (f"{KT}/podglad_{n}.jpg" if PODGLAD else f"{R.K}/rendery/{n}.jpg"); s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 92; bpy.ops.render.render(write_still=True)


# ---------- sceny ----------
ORZECH = lambda: drewno("orzech", (.07, .032, .015), (.15, .072, .034), (.24, .125, .062))
def wieczor_scena():
    pokoj((.10, .13, .17)); mebel(ORZECH()); stojak(PRZOD, "czarny", "PXSX"); gry(PRZOD, "PXSX", (11, 11, 15, 9))
    tv(4.9, 1.3, PODL, 8.6); lampa(-1.7, 1.2, PODL, 5); pad(5.4, -1.1, PODL, .45, (.75, .75, .74)); roslina(-3.6, 1.5, PODL, .95); plakat(-.4, 5.0, 2.6, 3.6, 3, 3.4)
    for x0, x1, c in ((-5, 4.2, (.55, .10, 1)), (4.2, 16, (.05, .45, 1))): box(Matrix(), x0, x1, 3.12, 3.2, PODL - .1, PODL - .02, gladki(f"led{x0}", c, .5, em=14))
    swiatlo((-4, -9, 9), (2, 0, 1.5), 900, 4, (1, .82, .64)); swiatlo((11, -7, 5), (2, 0, 1.5), 300, 3, (.55, .72, 1))
def wieczor():
    wieczor_scena(); ujecie("pokoj_1_wieczor", (5.0, -14.0, 3.7), (3.5, .5, 1.85), 49, (1.7, -.1, 1.7), 1.1, .45, (.05, .07, .12, .25))
def zblizenie():
    wieczor_scena(); ujecie("pokoj_2_zblizenie", (4.6, -5.6, 2.9), (1.85, 0, 1.75), 47, (1.75, -.15, 1.75), .6, .3, (.05, .07, .12, .25))
def dzien():
    pokoj((.70, .68, .63)); mebel(drewno("dab", (.36, .23, .125), (.47, .32, .185), (.56, .40, .25), .45), front=gladki("bialyfront", (.76, .75, .72), .45)); stojak(PRZOD, "bialy", "XPSP"); gry(PRZOD, "XPSP", (11, 11, 15, 8), 5)
    roslina(5.3, 1.4, PODL, 1.15, 4); pad(5.0, -1.2, PODL, -.35, (.03, .03, .035)); plakat(-3.9, 1.6, 2.6, 3.6, 2, 3.4); plakat(6.9, 2.9, 2.6, 3.6, 3, 3.4); lampa(-1.5, 1.4, PODL, .5, .6)
    swiatlo((-11, -5, 8), (2, 0, 1), 2100, 5, (1, .95, .88)); swiatlo((9, -9, 6), (2, 0, 1), 260, 6, (.8, .9, 1))
    ujecie("pokoj_3_dzien", (.6, -12.8, 3.5), (2.2, .5, 1.8), 48, (1.7, -.1, 1.7), 1.1, .15, (.8, .9, 1, .5))
if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(__file__)); os.makedirs(KT, exist_ok=True)
    for n in [a for a in sys.argv[2:] if a[0] != "-"] or ["wieczor", "zblizenie", "dzien"]: R.scena(); globals()[n]()
