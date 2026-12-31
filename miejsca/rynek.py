# Rynek miasteczka: kamienice, lampy, drzewa, lawka. buduj() zwraca uchwyty, swiat(u, tryb) ustawia pore dnia.
# Srodek placu = (0, 0). Lawka: (0, 2.2). Latarnia do uderzenia: (1.9, .3).
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

CZCIONKA = r"C:\Windows\Fonts\ariblk.ttf"


def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def mat(nazwa, kolor, rough=.8, emis=0.0, metal=0.0):
    m = bpy.data.materials.new(nazwa); m.use_nodes = True; b = bsdf(m)
    b.inputs["Base Color"].default_value = (*kolor, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Emission Color"].default_value = (*kolor, 1); b.inputs["Emission Strength"].default_value = emis
    return m


def emisja(m, sila, kolor=None):
    b = bsdf(m); b.inputs["Emission Strength"].default_value = sila
    if kolor:
        b.inputs["Emission Color"].default_value = (*kolor, 1); b.inputs["Base Color"].default_value = (*kolor, 1)


def mur(nazwa, k1, k2, fuga, podloga=False, szer=.5, wys=.22):
    m = mat(nazwa, k1, .9); nt = m.node_tree; b = bsdf(m); L = nt.links.new
    g = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1
    for n, k in (("Color1", k1), ("Color2", k2), ("Mortar", fuga)): br.inputs[n].default_value = (*k, 1)
    br.inputs["Mortar Size"].default_value = .012; br.inputs["Brick Width"].default_value = szer; br.inputs["Row Height"].default_value = wys
    if podloga: L(g.outputs["Object"], br.inputs["Vector"])
    else:                                     # sciany: x+y w poziomie, z w pionie
        s = nt.nodes.new("ShaderNodeSeparateXYZ"); a = nt.nodes.new("ShaderNodeMath"); c = nt.nodes.new("ShaderNodeCombineXYZ")
        L(g.outputs["Object"], s.inputs[0]); L(s.outputs["X"], a.inputs[0]); L(s.outputs["Y"], a.inputs[1]); L(a.outputs[0], c.inputs["X"]); L(s.outputs["Z"], c.inputs["Y"]); L(c.outputs[0], br.inputs["Vector"])
    sz = nt.nodes.new("ShaderNodeTexNoise"); sz.inputs["Scale"].default_value = 1.3; sz.inputs["Detail"].default_value = 6; L(g.outputs["Object"], sz.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeMapRange")
    for n, v in (("From Min", .3), ("From Max", .7), ("To Min", .72), ("To Max", 1.15)): r.inputs[n].default_value = v
    L(sz.outputs[0], r.inputs["Value"])
    v = nt.nodes.new("ShaderNodeVectorMath"); v.operation = "SCALE"; L(br.outputs["Color"], v.inputs[0]); L(r.outputs[0], v.inputs["Scale"]); L(v.outputs[0], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .5; bp.inputs["Distance"].default_value = .02; bp.invert = True; L(br.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
    return m


def buduj(ziarno=4):
    random.seed(ziarno); sc = bpy.context.scene; bm = {}; M = {}; lampy = []; I = Matrix()

    def siatka(m):
        M[m.name] = m
        return bm.setdefault(m.name, bmesh.new())

    def pud(m, w, d, h, x, y, z, T=I):
        for v in bmesh.ops.create_cube(siatka(m), size=1)["verts"]: v.co = T @ Vector((v.co.x * w + x, v.co.y * d + y, v.co.z * h + z))

    def walec(m, r0, r1, h, x, y, z, n=16):
        for v in bmesh.ops.create_cone(siatka(m), cap_ends=True, segments=n, radius1=r0, radius2=r1, depth=h)["verts"]: v.co += Vector((x, y, z))

    def kula(m, r, x, y, z, seg=2, los=0.0, pl=1.0):
        for v in bmesh.ops.create_icosphere(siatka(m), subdivisions=seg, radius=r)["verts"]: v.co = Vector((v.co.x, v.co.y, v.co.z * pl)) * (1 + random.uniform(-los, los)) + Vector((x, y, z))

    BIALY, SZYBA, DREWNO, CIEMNY = mat("bialy_tynk", (.78, .74, .66)), mat("szyba", (1.0, .72, .32), .2), mat("drewno", (.36, .17, .07)), mat("metal_ciemny", (.03, .035, .045), .45)
    DACH, LISC, LISC2, PIEN = mat("dach", (.30, .07, .045)), mat("lisc", (.12, .38, .07)), mat("lisc2", (.22, .50, .10)), mat("pien", (.20, .11, .06))
    ZAR, CHM, TRAWA, GW = mat("zarowka", (1.0, .78, .42), .3), mat("chmura", (.95, .96, 1), 1), mat("trawa", (.16, .40, .09), 1), mat("gwiazda", (.8, .88, 1), .5, 3)
    MURY = [mur("cegla", (.50, .13, .07), (.62, .20, .11), (.55, .50, .45)), mur("mur_zolty", (.85, .56, .16), (.90, .62, .22), (.72, .50, .22)), mur("mur_mietowy", (.22, .58, .48), (.28, .64, .53), (.20, .46, .40)), mur("mur_niebieski", (.20, .38, .68), (.25, .44, .74), (.18, .30, .52)), mur("mur_rozowy", (.80, .36, .38), (.85, .42, .43), (.62, .30, .32))]
    MARK = [mat("markiza%d" % i, k) for i, k in enumerate(((.80, .05, .05), (.02, .40, .40), (.95, .55, .02), (.35, .10, .60)))]
    pud(mur("bruk", (.40, .37, .35), (.50, .46, .42), (.24, .22, .21), True, .62, .42), 60, 60, .2, 0, 0, -.1)

    def dom(x, y, rot, w, h, k, mk, napis=None):
        T = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, "Z"); d = 3.0     # przod domu patrzy w -Y
        pud(MURY[k], w, d, h, 0, d / 2, h / 2, T); pud(BIALY, w + .12, d + .1, .35, 0, d / 2 - .02, .175, T); pud(BIALY, w + .3, d + .3, .22, 0, d / 2, h + .08, T); pud(BIALY, w + .08, .1, .12, 0, -.03, 3.05, T)
        b = siatka(DACH); a = w / 2 + .2
        q = [b.verts.new(T @ Vector(p)) for p in ((-a, -.2, h + .18), (a, -.2, h + .18), (a, d + .2, h + .18), (-a, d + .2, h + .18), (-a, d / 2, h + 1.7), (a, d / 2, h + 1.7))]
        for f in ((0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)): b.faces.new([q[i] for i in f])
        n = max(2, round(w / 1.45)); zz = 4.05; pi = 0
        while zz + .7 < h:
            for i in range(n):
                xx = (i + .5) / n * w - w / 2
                for m, ww, dd, hh, yy, dz in ((BIALY, .92, .14, 1.22, -.02, 0), (SZYBA, .72, .14, 1.02, -.05, 0), (BIALY, .05, .16, 1.02, -.06, 0), (BIALY, .72, .16, .05, -.06, .15), (BIALY, 1.05, .3, .09, -.08, -.64)): pud(m, ww, dd, hh, xx, yy, zz + dz, T)
                if (i + pi) % 2 == 0:
                    pud(DREWNO, .84, .2, .16, xx, -.16, zz - .52, T)
                    for j in range(5):
                        p = T @ Vector((xx - .34 + .17 * j, -.17, zz - .38)); kula(LISC2 if j % 2 else MARK[(k + pi) % 4], .10, p.x, p.y, p.z, 1, .15)
            zz += 1.75; pi += 1
        ww = w - 2.1; dx = -w / 2 + .85
        pud(DREWNO, 1.0, .14, 2.15, dx, -.03, 1.25, T); pud(SZYBA, .56, .16, .6, dx, -.05, 1.85, T)
        pud(BIALY, ww + .2, .12, 1.75, .75, -.02, 1.55, T); pud(SZYBA, ww, .14, 1.55, .75, -.04, 1.55, T)
        for i in (1, 2): pud(BIALY, .06, .16, 1.55, .75 - ww / 2 + ww * i / 3, -.05, 1.55, T)
        il = max(4, round((ww + .4) / .32)); sz = (ww + .5) / il
        for i in range(il):                   # markiza w paski
            b = siatka(MARK[mk] if i % 2 else BIALY); x0 = .75 - (ww + .5) / 2 + i * sz; x1 = x0 + sz
            for pr in (((x0, 0, 2.95), (x1, 0, 2.95), (x1, -.85, 2.52), (x0, -.85, 2.52)), ((x0, -.85, 2.52), (x1, -.85, 2.52), (x1, -.85, 2.32), (x0, -.85, 2.32))): b.faces.new([b.verts.new(T @ Vector(p)) for p in pr])
        if napis:
            pud(CIEMNY, ww * .95, .1, .5, .75, -.06, 3.50, T)
            c = bpy.data.curves.new(napis, "FONT"); c.body = napis; c.font = bpy.data.fonts.load(CZCIONKA, check_existing=True); c.align_x = c.align_y = "CENTER"; c.size = min(.36, ww * 1.25 / len(napis)); c.extrude = .015; c.materials.append(ZAR)
            o = bpy.data.objects.new(napis, c); sc.collection.objects.link(o); o.matrix_world = T @ Matrix.Translation((.75, -.13, 3.50)) @ Matrix.Rotation(math.pi / 2, 4, "X")

    for a in ((-7.6, 8.2, 0, 4.6, 7.2, 1, 0, "PIEKARNIA"), (-2.7, 8.6, 0, 4.9, 9.0, 0, 1, "KINO"), (2.4, 8.3, 0, 4.9, 7.4, 2, 2, "KAWIARNIA"), (7.4, 8.2, 0, 4.7, 8.8, 4, 3, "KSIĄŻKI"),
              (-10, 3.2, 90, 5.0, 8.8, 3, 2, "SKLEP"), (-10, -2.2, 90, 5.2, 7.2, 4, 1), (-10, -7.8, 90, 5.2, 9.0, 0, 0), (10, 3.2, -90, 5.0, 7.3, 1, 1, "LODY"), (10, -2.2, -90, 5.2, 9.0, 3, 0), (10, -7.8, -90, 5.2, 7.3, 2, 3),
              (7.6, -11.6, 180, 4.9, 7.2, 0, 2), (2.5, -12, 180, 4.9, 8.8, 1, 3, "POCZTA"), (-2.6, -11.7, 180, 4.9, 7.3, 3, 0, "ZABAWKI"), (-7.7, -11.6, 180, 4.8, 8.8, 2, 1)): dom(*a)

    for x, y in ((1.9, .3), (-4.2, 4.6), (4.4, 4.6), (-4.4, -5.2), (4.6, -5.2)):      # latarnie
        walec(CIEMNY, .17, .12, .3, x, y, .15); walec(CIEMNY, .055, .045, 3.0, x, y, 1.6); walec(CIEMNY, .09, .16, .14, x, y, 3.12); kula(ZAR, .2, x, y, 3.34, 3); walec(CIEMNY, .24, .04, .16, x, y, 3.56)
        l = bpy.data.lights.new("lampa", "POINT"); l.color = (1, .72, .38); l.shadow_soft_size = .2; o = bpy.data.objects.new("lampa", l); o.location = (x, y, 3.2); sc.collection.objects.link(o); lampy.append(l)
    for (x0, y0), (x1, y1) in (((-4.2, 4.6), (4.4, 4.6)), ((-4.4, -5.2), (4.6, -5.2)), ((-4.2, 4.6), (-4.4, -5.2)), ((4.4, 4.6), (4.6, -5.2))):   # lampki na sznurku
        pop = None
        for i in range(25):
            t = i / 24; p = Vector((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 4.3 - math.sin(math.pi * t)))
            if i % 2: kula(ZAR, .075, p.x, p.y, p.z - .07, 2)
            if pop:
                w = p - pop; pud(CIEMNY, w.length, .015, .015, 0, 0, 0, Matrix.Translation((p + pop) / 2) @ w.to_track_quat("X", "Z").to_matrix().to_4x4())
            pop = p
        for x, y in ((x0, y0), (x1, y1)): walec(CIEMNY, .03, .03, 1.0, x, y, 3.9)
    for x, y, r in ((-6.6, 6.0, 1.05), (6.7, 6.1, 1.1), (-6.9, -1.0, 1.0), (7.0, .6, 1.0), (-6.4, -7.6, 1.1), (6.6, -7.4, 1.05), (0, -8.6, 1.0)):     # drzewa
        walec(PIEN, .2, .13, 2.4, x, y, 1.2); pud(TRAWA, 1.7, 1.7, .22, x, y, .11); pud(BIALY, 1.9, 1.9, .16, x, y, .08)
        for i in range(9):
            a = i * 2.4; kula(LISC if i % 3 else LISC2, r * random.uniform(.5, .72), x + math.cos(a) * r * .55, y + math.sin(a) * r * .55, 2.7 + random.uniform(-.2, .95), 3, .05, .85)
    for i in range(3): pud(DREWNO, 2.3, .16, .06, 0, 2.02 + i * .19, .50)          # lawka
    for z in (.80, 1.0): pud(DREWNO, 2.3, .05, .15, 0, 2.60, z)
    for x in (-.9, .9): pud(CIEMNY, .08, .5, .47, x, 2.2, .235); pud(CIEMNY, .08, .06, 1.05, x, 2.55, .55)
    for x, y in ((-3.0, 3.2), (3.0, 3.2), (-3.2, -4.6), (3.2, -4.6)):              # donice
        walec(DREWNO, .34, .42, .5, x, y, .25)
        for i in range(12):
            a = i * 2.4; q = .30 * math.sqrt((i + .5) / 12); xx, yy = x + math.cos(a) * q, y + math.sin(a) * q
            kula(MARK[i % 4], .10, xx, yy, .66 + random.uniform(-.05, .1), 1, .1); kula(LISC, .13, xx, yy, .54, 1, .1)
    for i in range(16):                                                             # chmury
        a = i * math.pi / 8 + random.uniform(-.1, .1); R = random.uniform(38, 48); z = random.uniform(15, 25)
        for j in range(6): kula(CHM, random.uniform(1.6, 3.0), math.cos(a) * R + random.uniform(-4, 4), math.sin(a) * R + random.uniform(-4, 4), z + random.uniform(-.6, 1.2), 3, .02, .6)
    for i in range(170):                                                            # gwiazdy
        a = random.uniform(0, 6.283); e = random.uniform(.16, 1.2); kula(GW, random.uniform(.05, .12), 58 * math.cos(a) * math.cos(e), 58 * math.sin(a) * math.cos(e), 58 * math.sin(e), 1)

    ob = {}
    for n, b in bm.items():
        me = bpy.data.meshes.new(n); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); me.materials.append(M[n]); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); ob[n] = o
        if n in ("lisc", "lisc2", "chmura", "zarowka", "gwiazda"):
            for p in me.polygons: p.use_smooth = True
    w = bpy.data.worlds.new("niebo"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]
    g = nt.nodes.new("ShaderNodeTexCoord"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(g.outputs["Generated"], s.inputs[0]); nt.links.new(s.outputs["Z"], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); r.color_ramp.elements[0].position = 0; r.color_ramp.elements[1].position = .55
    sl = {}
    for n, rot in (("slonce", (50, 0, -38)), ("odbicie", (62, 0, 135))):
        l = bpy.data.lights.new(n, "SUN"); l.angle = .12; o = bpy.data.objects.new(n, l); o.rotation_euler = [math.radians(v) for v in rot]; sc.collection.objects.link(o); sl[n] = l
    sl["odbicie"].use_shadow = False
    return dict(M=M, ob=ob, lampy=lampy, bg=bg, niebo=r.color_ramp, slonce=sl["slonce"], odbicie=sl["odbicie"])


TRYBY = {  # niebo dol, niebo gora, sila nieba, slonce (kolor, sila), odbicie (kolor, sila), okna, zarowki, lampy
    "dzien": ((.62, .82, 1.0), (.10, .34, .85), .75, (1, .93, .80), 3.4, (.75, .85, 1), .7, 0.0, 0.0, 0),
    "wieczor": ((1.0, .42, .22), (.10, .07, .30), .55, (1, .52, .30), 1.3, (.55, .45, 1), .8, 1.1, 2.2, 130),
    "ciemno": ((.045, .075, .20), (.008, .014, .055), 1.15, (.50, .66, 1), 1.35, (.42, .56, 1), .75, 0.0, 0.0, 0),
    "final": ((.10, .08, .28), (.015, .018, .08), 1.2, (.92, .86, 1), 1.9, (1, .68, .48), 1.5, 1.3, 2.6, 190),
}


def swiat(u, tryb, moc=1.0):
    """moc 0-1 mnozy okna, zarowki i lampy (miganie, zapalanie)."""
    d, g, s, ks, es, ko, eo, ok, za, la = TRYBY[tryb]; dz = tryb == "dzien"
    e = u["niebo"].elements; e[0].color = (*d, 1); e[1].color = (*g, 1); u["bg"].inputs[1].default_value = s
    u["slonce"].color = ks; u["slonce"].energy = es; u["odbicie"].color = ko; u["odbicie"].energy = eo
    emisja(u["M"]["szyba"], ok * moc, (.16, .30, .42) if dz else (1.0, .66, .26) if ok * moc > .05 else (.02, .035, .07))
    emisja(u["M"]["zarowka"], za * moc, (1, .85, .6) if za * moc > .05 else (.5, .5, .5))
    for l in u["lampy"]: l.energy = la * moc
    u["ob"]["gwiazda"].hide_render = tryb in ("dzien", "wieczor"); u["ob"]["chmura"].hide_render = tryb in ("ciemno", "final")
