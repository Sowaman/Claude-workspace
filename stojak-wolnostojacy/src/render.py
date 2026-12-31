"""Wizualizacje (pip install bpy). python src/render.py [nazwa ...]"""
import bpy, bmesh, math, os, random, sys
from mathutils import Matrix, Vector
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
S, TO, T, A, B, D = 343.0, 5.0, 4.0, 173.0, 156.0, 130.0
W, STOP_U = TO + B + T, 90
U = Matrix.Scale(0.01, 4)
_P = U @ Matrix(((-1,0,0,S),(0,0,1,0),(0,1,0,0),(0,0,0,1)))  # model -> świat, widok od przodu
KAT=math.radians(5); PODL=-(6+138*math.tan(KAT))*math.cos(KAT)/100  # poziom blatu
PRZOD = Matrix.Rotation(-KAT,4,'X') @ _P
STOL = U                                                        # przodem do stołu
def C4(i): return Matrix.Translation((S/2,S/2,0)) @ Matrix.Rotation(math.pi/2*i,4,'Z') @ Matrix.Translation((-S/2,-S/2,0))
Tr = lambda *v: Matrix.Translation(v)
KOL = dict(czarny=(.012,.012,.014), bialy=(.82,.82,.80), zielony=(.13,.95,.03), szafka=(.80,.79,.77))
_m = {}
def mat(n, c=None, r=.4, em=0, tr=0):
    if n in _m: return _m[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    c = c or KOL[n]; b.inputs["Base Color"].default_value = (*c,1); b.inputs["Roughness"].default_value = r
    if em: b.inputs["Emission Color"].default_value=(*c,1); b.inputs["Emission Strength"].default_value=em
    if tr: b.inputs["Transmission Weight"].default_value=tr
    _m[n] = m; return m
def fil(n):
    return {"zielony":lambda:mat("zielony",em=.12), "przezr":lambda:mat("przezr",(.93,.96,.97),.18,tr=.85)}.get(n, lambda:mat(n))()
def stl(plik, M, kol, kol2=None):
    before=set(bpy.data.objects); bpy.ops.wm.stl_import(filepath=f"{K}/stl/{plik}.stl")
    o=(set(bpy.data.objects)-before).pop(); me=o.data; me.materials.clear(); me.materials.append(fil(kol))
    if kol2:
        me.materials.append(fil(kol2)); b=bmesh.new(); b.from_mesh(me)
        bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,0,3),plane_no=(0,0,1))
        for f in b.faces: f.material_index = int(f.calc_center_median().z<3.0001)
        b.to_mesh(me); b.free()
    o.matrix_world=M; return o
def box(M, x0,x1,y0,y1,z0,z1, m, bev=0):
    me=bpy.data.meshes.new("b"); b=bmesh.new(); bmesh.ops.create_cube(b,size=1)
    for v in b.verts: v.co=Vector((x0+(v.co.x+.5)*(x1-x0), y0+(v.co.y+.5)*(y1-y0), z0+(v.co.z+.5)*(z1-z0)))
    b.to_mesh(me); b.free(); o=bpy.data.objects.new("b",me); bpy.context.collection.objects.link(o); me.materials.append(m); o.matrix_world=M
    if bev: d=o.modifiers.new("v","BEVEL"); d.width=bev; d.segments=2
    return o
TYT=["KOSMICZNY RAJD","MIASTO CIENI","OSTATNI ZAMEK","TURBO LIGA 7","WYSPA MGIEŁ","NEONOWY ŚWIT","KRONIKI PÓŁNOCY","ZŁOTA FALA","PIXEL FARMA","STREFA ZERO","MECHANICZNE SERCE","LEŚNY DUCH","GRAND TOR","CICHY PORT","SMOCZA PRZEŁĘCZ"]
def gra(M4, i, x, y, t, h, g, zs, kaseta, r):
    M = M4 @ C4(i) @ Tr(x,y,zs-g)
    box(M,.15,t-.15,0,h,0,g,kaseta,.8)
    c=random.Random(r); hsv=__import__("colorsys").hsv_to_rgb(c.random(),c.uniform(.3,.85),c.uniform(.05,.6))
    box(M,1.2,t-1.2,3,h-3,-.12,1,mat(f"g{r}",hsv,.35))
    fl = i in (0,3)
    box(M,1.2,t-1.2,*((h-22,h-3) if fl else (3,22)),-.2,1,kaseta)
    cu=bpy.data.curves.new("t","FONT"); cu.body=TYT[r%15]; cu.size=6.2 if t>11 else 5; cu.align_x="CENTER"; cu.align_y="CENTER"
    cu.font=font; o=bpy.data.objects.new("t",cu); bpy.context.collection.objects.link(o); cu.materials.append(mat("napis",(.9,.9,.88),.5))
    R=Matrix(((0,1,0,0),(1,0,0,0),(0,0,-1,0),(0,0,0,1)))
    if fl: R=R@Matrix.Rotation(math.pi,4,'Z')
    o.matrix_world=M@Tr(t/2,h/2+(-8 if fl else 8),-.35)@R
def gry(M4, uklad="PXSX", ile=None):
    P=mat("ps",(.01,.07,.42),.2); X=mat("xb",(.03,.32,.03),.2); N=mat("sw",(.62,.01,.015),.2)
    for i,k in enumerate(uklad):
        t,h,g,zs,m = (10,170,104,89,N) if k=="S" else (14,171.5,135,120,P if k=="P" else X)
        n=(15 if k=="S" else 11) if ile is None else ile
        for j in range(n):
            x = W-T-.2-(j+1)*(t+.03) if i==3 else TO+.1+j*(t+.03)
            y = TO+A-h-.05 if i in(2,) else TO+.05
            gra(M4,i,x,y,t,h,g,zs,m,i*20+j)
def stojak(M4, kol="czarny", akc="zielony", kl=0, klucz=True, kols=None, dz=None, uklad="PXPX", nogi=0):
    for i in range(4):
        Q=M4@C4(i)@Tr(0,0,(dz or {}).get(i,0)); stl("01_modul_x4",Q,kols[i] if kols else kol,akc)
        stl("03_listwa_oporowa_x4",Q@Tr(TO,STOP_U,89 if uklad[i]=="S" else 120),"zielony")
    if klucz: stl("02_klucz_x1",M4@Tr(S/2,S/2,-2.4-kl),"zielony")
    if nogi is not None: nozki(M4,nogi)
def nozki(M4,off=0):
    # STL nóżki stoi spodem na stole: cofnij obrót (90+5 st.) i przesunięcie
    before=set(bpy.data.objects); bpy.ops.wm.stl_import(filepath=f"{K}/stl/04_nozka_x3.stl"); t=(set(bpy.data.objects)-before).pop()
    zc=lambda y,z: y*math.sin(math.pi/2+KAT)+z*math.cos(math.pi/2+KAT)
    zmin=zc(-6,138); bpy.data.objects.remove(t)
    N=Matrix.Rotation(-(math.pi/2+KAT),4,'X')@Tr(0,0,zmin)
    for x in (17,W-T-8,S-17): stl("04_nozka_x3",M4@Tr(x,-off,0)@N,"zielony")
def strzalka(M4,a,b):
    a,b=M4@Vector(a),M4@Vector(b); d=b-a; q=d.to_track_quat('Z','Y').to_matrix().to_4x4(); m=mat("strz",(1,.18,.01),.4,em=.1); L=d.length
    bpy.ops.mesh.primitive_cylinder_add(radius=.045,depth=L-.25); o=bpy.context.object; o.matrix_world=Tr(*(a+d*((L-.25)/2/L)))@q; o.data.materials.append(m)
    bpy.ops.mesh.primitive_cone_add(radius1=.13,depth=.28); o=bpy.context.object; o.matrix_world=Tr(*(a+d*((L-.13)/L)))@q; o.data.materials.append(m)
def scena():
    global font
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear()
    font=bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
def zdjecie(n, cel, skad, ogn=50, podl=0, tlo=(.55,.6,.66), sciana=None, w=1600, h=1200):
    s=bpy.context.scene; s.render.engine="CYCLES"; c=s.cycles; c.samples=32; c.adaptive_threshold=.03; s.render.threads_mode="FIXED"; s.render.threads=2; c.use_denoising=True; c.max_bounces=6
    s.view_settings.view_transform="AgX"; s.view_settings.look="AgX - Very High Contrast"; s.view_settings.exposure=-.4
    wo=bpy.data.worlds.new("w"); s.world=wo; wo.use_nodes=True; wo.node_tree.nodes["Background"].inputs[0].default_value=(.9,.95,1,1); wo.node_tree.nodes["Background"].inputs[1].default_value=.55
    pm=mat("podloga",tlo,.6); box(Matrix(),-60,60,-60,60 if sciana is None else sciana,podl-.1,podl,pm)
    if sciana is not None: box(Matrix(),-60,60,sciana,sciana+.1,podl,40,mat("sciana",(.60,.64,.66),.9))
    cel=Vector(cel)
    for p,e,sz in (((-5,-7,8),700,4),((7,-6,4),260,5)):
        l=bpy.data.lights.new("l","AREA"); l.energy=e; l.size=sz; o=bpy.data.objects.new("l",l); bpy.context.collection.objects.link(o); o.location=cel+Vector(p); o.rotation_euler=(cel-o.location).to_track_quat('-Z','Y').to_euler()
    ca=bpy.data.cameras.new("c"); ca.lens=ogn; o=bpy.data.objects.new("c",ca); bpy.context.collection.objects.link(o); o.location=skad; o.rotation_euler=(cel-Vector(skad)).to_track_quat('-Z','Y').to_euler(); s.camera=o
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.filepath=f"{K}/rendery/{n}.jpg"; s.render.image_settings.file_format="JPEG"; s.render.image_settings.quality=90
    bpy.ops.render.render(write_still=True)
c=S/200
DR=(.42,.27,.15)
def blat():
    d=mat("blat",(.36,.22,.12),.45); box(Matrix(),-6,9.5,-2.2,3,PODL-.25,PODL,d,.03); box(Matrix(),-5.8,9.3,-1.9,3,PODL-4,PODL-.27,mat("front",(.75,.74,.72),.5))
def r01():
    blat(); stojak(PRZOD,uklad="PXSX"); gry(PRZOD); zdjecie("01_na_szafce",(c+.3,.4,c-.1),(6.2,-10.5,c+2.2),52,PODL-4,(.3,.3,.32),3.1)
def r02():
    stojak(PRZOD,uklad="PXSX"); gry(PRZOD); zdjecie("02_przod",(c,0,c-.05),(c,-12,c+.3),78,PODL,DR,3.95,1400,1400)
def r03():
    stojak(PRZOD,uklad="PXSX"); gry(PRZOD); zdjecie("03_bok",(c,.5,c-.1),(14.5,-1.5,c+.9),68,PODL,DR)
def r04():
    for i,(k,a,ks) in enumerate((("czarny","zielony",None),("bialy","zielony",None),("czarny","bialy",["czarny","bialy"]*2),("przezr","zielony",None))):
        M=PRZOD@Tr(-i*420+630,0,0); stojak(M,k,a,kols=ks)
    zdjecie("04_kolory",(c,0,c-.1),(c,-20,c+4.5),40,PODL,w=2000,h=800)
def k1():
    stl("01_modul_x4",STOL,"czarny","zielony"); stl("03_listwa_oporowa_x4",STOL@Tr(TO,250,120),"zielony"); strzalka(STOL,(83,238,124),(83,115,124))
    zdjecie("krok1_listwa",(.75,1.1,.7),(-2.5,6.5,6.2),50)
def k2():
    stojak(STOL,klucz=False,dz={3:120},nogi=None); strzalka(STOL,(83,270,330),(83,270,260)); zdjecie("krok2_moduly",(c,c,.9),(-4.2,-5.0,9.2),50)
def k3():
    stojak(_P,kl=150,nogi=None); strzalka(_P,(S/2+45,S/2,-175),(S/2+45,S/2,-30)); zdjecie("krok3_klucz",(c,-.4,c),(6.2,-8,c+3),52,0)
def k4():
    stojak(_P,nogi=70)
    for x in (17,W-T-8,S-17): strzalka(_P,(x,-55,-45),(x,-8,-45))
    zdjecie("krok4_nozki",(c,.2,c-.7),(5.6,-9.5,c+.6),56,-1.05)
def k5():
    stojak(PRZOD,uklad="PXSX"); gry(PRZOD,"PXSX",4)
    gra(PRZOD@Tr(0,0,-150),0,TO+.1+4*14.03,TO,14,171.5,135,120,mat("ps"),4)
    zdjecie("krok5_gry",(c,-.2,c-.1),(4.5,-9.5,c+1.6),55,PODL)
R=dict(r01=r01,r02=r02,r03=r03,r04=r04,k1=k1,k2=k2,k3=k3,k4=k4,k5=k5)
if __name__ == "__main__":
    for n in sys.argv[1:] or R: scena(); R[n]()
