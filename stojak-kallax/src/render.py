"""Wizualizacje (pip install bpy). python src/render.py [nazwa ...]"""
import bpy, bmesh, math, os, random, sys
from mathutils import Matrix, Vector
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
S, TO, T, A, B, D = 333.4, 2.4, 4.0, 173.0, 151.6, 130.0
W, STOP_U = TO + B + T, 90
U = Matrix.Scale(0.01, 4)
PRZOD = U @ Matrix(((-1,0,0,S),(0,0,1,0),(0,1,0,0),(0,0,0,1)))  # model -> świat, widok od przodu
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
        n=(15 if k=="S" else 10) if ile is None else ile
        for j in range(n):
            x = W-T-.2-(j+1)*(t+.03) if i==3 else TO+.1+j*(t+.03)
            y = TO+A-h-.05 if i in(2,) else TO+.05
            gra(M4,i,x,y,t,h,g,zs,m,i*20+j)
def wkladka(M4, kol="czarny", akc="zielony", kl=0, bez=(), klucz=True, listwy=True, kols=None, dz=None):
    for i in range(4):
        if i in bez: continue
        Q=M4@C4(i)@Tr(0,0,(dz or {}).get(i,0)); stl("01_modul_x4",Q,kols[i] if kols else kol,akc)
        if listwy: stl("03_listwa_oporowa_x4",Q@Tr(TO,STOP_U,120),"przezr" if akc=="przezr" else "zielony")
    if klucz: stl("02_klucz_x1",M4@Tr(S/2,S/2,-2.4-kl),"zielony" if akc!="przezr" else "przezr")
def kallax(nx=2,ny=2,ox=0,oy=0):
    m=mat("szafka",r=.45); O=336; d=15; e=38; x0=-1.3-ox*(O+d); y0=-oy*(O+d); X=nx*O+(nx-1)*d; Y=ny*O+(ny-1)*d; z=(3,393)
    M=PRZOD
    box(M,x0-e,x0+X+e,y0-e,y0,*z,m,.6); box(M,x0-e,x0+X+e,y0+Y,y0+Y+e,*z,m,.6)
    box(M,x0-e,x0,y0,y0+Y,*z,m,.6); box(M,x0+X,x0+X+e,y0,y0+Y,*z,m,.6)
    for i in range(1,nx): box(M,x0+i*O+(i-1)*d,x0+i*(O+d),y0,y0+Y,*z,m,.6)
    for j in range(1,ny): box(M,x0,x0+X,y0+j*O+(j-1)*d,y0+j*(O+d),*z,m,.6)
    return y0-e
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
def r01():
    p=kallax(2,2,0,1); wkladka(PRZOD); gry(PRZOD)
    M=PRZOD@Tr(351,-351,0); wkladka(M,"bialy"); gry(M,"XSPP")
    zdjecie("01_w_szafce",(-.1,1,c-1.75),(4.6,-13.5,c+1.6),52,p/100,(.42,.27,.15),3.95)
def r02():
    p=kallax(1,1); wkladka(PRZOD); gry(PRZOD); zdjecie("02_przod",(c,0,c),(c,-11,c+.25),78,p/100,(.42,.27,.15),3.95,1400,1400)
def r03():
    p=kallax(1,1); wkladka(PRZOD); zdjecie("03_pusty",(c,.3,c),(4.2,-9.5,c+1.9),62,p/100,(.42,.27,.15),3.95)
def r04():
    for i,(k,a,ks) in enumerate((("czarny","zielony",None),("bialy","zielony",None),("czarny","bialy",["czarny","bialy"]*2),("przezr","zielony",None))):
        M=PRZOD@Tr(-i*400+600,0,0); wkladka(M,k,a,kols=ks)
    zdjecie("04_kolory",(c,0,c-.1),(c,-20,c+4.5),42,-.08,w=2000,h=900)
def k1():
    stl("01_modul_x4",STOL,"czarny","zielony"); stl("03_listwa_oporowa_x4",STOL@Tr(TO,250,120),"zielony"); strzalka(STOL,(78,238,124),(78,115,124))
    zdjecie("krok1_listwa",(.75,1.1,.7),(-2.5,6.5,6.2),50)
def k2():
    wkladka(STOL,klucz=False,dz={3:120}); strzalka(STOL,(80,265,300),(80,265,150+90)); zdjecie("krok2_moduly",(c,c,.9),(-4.2,-5.0,9.2),50)
def k3():
    M=PRZOD; wkladka(M,kl=150); strzalka(M,(S/2+45,S/2,-175),(S/2+45,S/2,-30)); zdjecie("krok3_klucz",(c,-.4,c),(6.2,-8,c+3),52,-.08)
def k4():
    p=kallax(1,1); M=PRZOD@Tr(0,0,-230); wkladka(M)
    for y in (60,275): strzalka(PRZOD,(-60,y,-200),(-60,y,-25))
    zdjecie("krok4_szafka",(c,-.6,c),(8,-9,c+3.6),45,p/100)
def k5():
    p=kallax(1,1); wkladka(PRZOD); gry(PRZOD,"PXSX",4); M=PRZOD@Tr(0,0,-150)
    gra(M,0,TO+.1+4*14.03,TO,14,171.5,135,120,mat("ps"),4); strzalka(PRZOD,(TO+63,90,-250),(TO+63,90,-165)) if 0 else None
    zdjecie("krok5_gry",(c,-.2,c),(4.5,-9.5,c+1.6),55,p/100)
R=dict(r01=r01,r02=r02,r03=r03,r04=r04,k1=k1,k2=k2,k3=k3,k4=k4,k5=k5)
for n in sys.argv[1:] or R: scena(); R[n]()
