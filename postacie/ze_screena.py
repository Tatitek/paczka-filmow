# Robi postac 3D ze screena skina: fryzura, kolory, wzory z ubran i dodatki.
# blender -b --factory-startup -P postacie/ze_screena.py -- Projekty/<nazwa>/postac.json [--nadpisz]
# Opis pol: .claude/skills/postac-ze-screena/SKILL.md, wzor: szablony/postac_przyklad.json
import sys; sys.dont_write_bytecode = True
import bpy, bmesh, json, math, os
import numpy as np
from mathutils import Vector, Matrix
TU = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index("--") + 1:]; PLIK = os.path.abspath(A[0]); D = json.load(open(PLIK, encoding="utf-8-sig")); KAT = os.path.dirname(PLIK)
GOTOWE = ("franek", "kacper", "marek", "ola", "olek", "zuzia", "babcia")
def blad(t): print("BLAD:", t); sys.stdout.flush(); os._exit(1)


NAZWA = D.get("nazwa", "ja"); CEL = os.path.join(TU, NAZWA + ".blend"); FRYZ = D.get("fryzura", "franek")
if NAZWA in GOTOWE or not NAZWA.replace("_", "").isalnum(): blad("nazwa: tylko litery i cyfry, inna niz gotowe postacie")
if os.path.exists(CEL) and "--nadpisz" not in A: blad("postac " + NAZWA + " juz istnieje, zmien nazwe albo dodaj --nadpisz")
if FRYZ != "brak" and FRYZ not in GOTOWE: blad("fryzura: brak albo " + ", ".join(GOTOWE))
bpy.ops.wm.open_mainfile(filepath=os.path.join(TU, (FRYZ if FRYZ != "brak" else "marek") + ".blend"))
KOL = bpy.data.collections["POSTAC"]; ARM = next(o for o in bpy.data.objects if o.type == "ARMATURE"); ARM.name = NAZWA
OB = {o.name: o for o in bpy.data.objects if o.type == "MESH"}

# ---------------- screen: tablica [y od gory, x, rgba]
SCR = None
if D.get("screen"):
    p = os.path.join(KAT, D["screen"])
    if not os.path.exists(p): blad("nie ma screena " + p)
    im = bpy.data.images.load(p); W, H = im.size; SCR = np.array(im.pixels[:], np.float32).reshape(H, W, 4)[::-1]; bpy.data.images.remove(im)


def lin(v): v = np.asarray(v, float); return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)


def kolor(k):
    """'#RRGGBB' albo [x, y] = punkt na screenie (srodkowa wartosc z kwadratu 9x9)."""
    if isinstance(k, str): h = k.lstrip("#"); return (*lin([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]), 1)
    if SCR is None: blad("kolor z punktu wymaga pola screen")
    x, y = map(int, k)
    if not (0 <= x < SCR.shape[1] and 0 <= y < SCR.shape[0]): blad(f"punkt {k} jest poza screenem {SCR.shape[1]}x{SCR.shape[0]}")
    return (*lin(np.median(SCR[max(0, y - 4):y + 5, max(0, x - 4):x + 5, :3].reshape(-1, 3), 0)), 1)


def ustaw(m, k):
    w = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    for l in list(w.links): m.node_tree.links.remove(l)
    w.default_value = kolor(k)


def mat(n, k, chrop=.6, metal=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = kolor(k); b.inputs["Roughness"].default_value = chrop; b.inputs["Metallic"].default_value = metal; return m


# ---------------- kolory i czesci
def usun(*n):
    for x in list(OB):
        if x.split(".")[0] in n: bpy.data.objects.remove(OB.pop(x))


usun("szelka", "kieszen")
if FRYZ == "brak": usun("wlosy", "wlosy_czepek")
for pole, n in (("skora", "skora_m"), ("koszulka", "koszulka"), ("spodnie", "spodnie"), ("buty", "but"), ("podeszwa", "podeszwa"), ("czapka", "czapka"), ("czapka_pasek", "czapka_pasek")):
    if D.get(pole) and n in bpy.data.materials: ustaw(bpy.data.materials[n], D[pole])
if D.get("pasek", "brak") == "brak": usun("pas", "klamra")
else: ustaw(bpy.data.materials["pasek"], D["pasek"])
if D.get("kolnierz", "brak") == "brak": usun("kolnierz")
else: ustaw(bpy.data.materials["dodatek"], D["kolnierz"])
if D.get("rekawy"):                                                # inny kolor rekawow, np. bluzka bez rekawow = kolor skory
    m = mat("rekawy", D["rekawy"], .8)
    for n in ("rekaw.L", "rekaw.R", "lokiec.L", "lokiec.R"): OB[n].data.materials[0] = m
if D.get("dlugie_rekawy"):
    m = OB["rekaw.L"].data.materials[0]
    for n in ("przedramie.L", "przedramie.R"): OB[n].data.materials[0] = m
if D.get("wlosy"):
    n = kolor(D["wlosy"])[:3]
    for x in ("wlosy", "wlosy_czepek"):
        if x in OB and "kolor" in OB[x].data.color_attributes and OB[x].data.materials[0].name.startswith("wlosy"):
            d = OB[x].data.color_attributes["kolor"].data; j = [max(q.color[:3]) for q in d]; sr = sum(j) / len(j) or 1
            for q, v in zip(d, j): q.color = [min(1, c * v / sr) for c in n] + [1]


# ---------------- wzory: 4 rogi na screenie (lewy gorny, prawy gorny, prawy dolny, lewy dolny) -> prosty obrazek na przodzie czesci
MAR = D.get("margines", .025)                                      # tyle ucina z brzegow, zeby nie zlapac tla


MAR = D.get("margines", .025)                                      # tyle ucina z brzegow, zeby nie zlapac tla


def wytnij(r, sz, wy, nazwa):
    if SCR is None: blad("wzory wymagaja pola screen")
    if len(r) == 2: (x0, y0), (x1, y1) = r; r = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
    if len(r) != 4: blad(f"{nazwa}: podaj 2 rogi (lewy gorny, prawy dolny) albo 4")
    M = []; b = []
    for (u, v), (x, y) in zip(((0, 0), (1, 0), (1, 1), (0, 1)), r): M += [[u, v, 1, 0, 0, 0, -u * x, -v * x], [0, 0, 0, u, v, 1, -u * y, -v * y]]; b += [x, y]
    h = np.append(np.linalg.solve(np.array(M, float), np.array(b, float)), 1).reshape(3, 3)
    u, v = np.meshgrid((np.arange(sz) + .5) / sz, (np.arange(wy) + .5) / wy); q = h @ np.stack([MAR + (1 - 2 * MAR) * u.ravel(), MAR + (1 - 2 * MAR) * v.ravel(), np.ones(u.size)]); x = np.clip(q[0] / q[2], 0, SCR.shape[1] - 1.001); y = np.clip(q[1] / q[2], 0, SCR.shape[0] - 1.001)
    i, k = y.astype(int), x.astype(int); a, c = (y - i)[:, None], (x - k)[:, None]
    o = (SCR[i, k] * (1 - a) * (1 - c) + SCR[i, k + 1] * (1 - a) * c + SCR[i + 1, k] * a * (1 - c) + SCR[i + 1, k + 1] * a * c).reshape(wy, sz, 4); o[..., 3] = 1
    im = bpy.data.images.new(nazwa, sz, wy); im.pixels[:] = o[::-1].ravel().tolist(); im.pack(); return im


CZ = {"koszulka": (("tulow",), .65, 1.25), "reka_lewa": (("rekaw.R", "lokiec.R", "przedramie.R"), .65, 1.24), "reka_prawa": (("rekaw.L", "lokiec.L", "przedramie.L"), .65, 1.24),
      "noga_lewa": (("udo.R", "kolano.R", "lydka.R"), .05, .65), "noga_prawa": (("udo.L", "kolano.L", "lydka.L"), .05, .65)}     # lewa/prawa = strona na screenie
for n, r in D.get("wzory", {}).items():
    if n not in CZ: blad(f"wzory: nieznana czesc {n}, dostepne: {', '.join(CZ)}")
    cz, z0, z1 = CZ[n]; im = wytnij(r, 512, round(512 * (z1 - z0) / (.54 if n == "koszulka" else .26)), "wzor_" + n)
    xs = [(OB[c].matrix_world @ v.co).x for c in cz for v in OB[c].data.vertices]; x0, x1 = min(xs), max(xs)
    for c in cz:
        me = OB[c].data; m = me.materials[0].copy(); m.name = f"wzor_{n}_{c}"; nt = m.node_tree; b = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED"); t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; t.extension = "EXTEND"; uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = "wzor"
        nt.links.new(uvn.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs["Base Color"]); me.materials.append(m); uv = me.uv_layers.new(name="wzor"); s = len(me.materials) - 1
        for p in me.polygons:
            bok = abs(p.normal.x) > abs(p.normal.y)
            if p.normal.y < -.45 or (n in D.get("dookola", []) and abs(p.normal.z) < .6):
                p.material_index = s
                for li in p.loop_indices: q = OB[c].matrix_world @ me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = (((q.y + .14) / .28) if bok and p.normal.y >= -.45 else (q.x - x0) / (x1 - x0), (q.z - z0) / (z1 - z0))

# ---------------- dodatki z prostych bryl
def bryla(n, ks, m, kosc, gladko=False, faza=.012):
    b = bmesh.new()
    for k in ks:
        q = bmesh.new(); t = k[0]; x, y, z, sx, sy, sz = k[1:7]; R = Matrix.LocRotScale(Vector((x, y, z)), Matrix.Rotation(math.radians(k[7]), 3, "XYZ"[k[8]]).to_quaternion() if len(k) > 7 else None, Vector((sx, sy, sz)))
        if t == "klocek":
            bmesh.ops.create_cube(q, size=1); bmesh.ops.transform(q, matrix=R, verts=q.verts); f = min(faza, min(sx, sy, sz) * .3); bmesh.ops.bevel(q, geom=q.edges[:], offset=f, segments=2, affect="EDGES", profile=.5)
        elif t == "kula": bmesh.ops.create_uvsphere(q, u_segments=24, v_segments=14, radius=.5, matrix=R)
        else: bmesh.ops.create_cone(q, cap_ends=True, segments=28, radius1=.5, radius2=0 if t == "stozek" else .5, depth=1, matrix=R)
        me = bpy.data.meshes.new("t"); q.to_mesh(me); q.free(); b.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(n); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); me.materials.append(m); o = bpy.data.objects.new(n, me); KOL.objects.link(o); o.parent = ARM
    for p in me.polygons: p.use_smooth = gladko
    g = o.vertex_groups.new(name=kosc); g.add(range(len(me.vertices)), 1, "REPLACE"); o.modifiers.new("Armature", "ARMATURE").object = ARM; OB[o.name] = o; return o


def utnij_wlosy(z):                                                 # pod czapka nie moga wystawac wlosy
    for x in ("wlosy", "wlosy_czepek"):
        if x in OB:
            b = bmesh.new(); b.from_mesh(OB[x].data); bmesh.ops.delete(b, geom=[v for v in b.verts if (OB[x].matrix_world @ v.co).z > z], context="VERTS"); b.to_mesh(OB[x].data); b.free()


GORA = 0 if FRYZ != "brak" else -.09                                 # bez wlosow dodatki na glowie siedza nizej
KOSCI = [b.name for b in ARM.data.bones]; TYPY = "okulary, czapka_z_daszkiem, sluchawki, korona, rogi, kocie_uszy, plecak, peleryna, krawat, lancuch, maska, klocek, kula, walec, stozek"
for nr, d in enumerate(D.get("dodatki", [])):
    t = d["typ"]; k = d.get("kolor", "#1A1A1E"); m = mat(f"dod_{nr}", k, d.get("chropowatosc", .5), d.get("metal", 0)); n = f"dod_{nr}_{t}"; k2 = mat(f"dod_{nr}b", d.get("kolor2", k), .5)
    if t == "okulary":
        z = 1.465; g = d.get("grubosc", .018); K = []
        for s in (-1, 1):
            for dz in (-.062, .062): K.append(("klocek", s * .108, -.250, z + dz, .168, .02, g))
            for dx in (-.080, .080): K.append(("klocek", s * .108 + dx, -.250, z, g, .02, .14))
            K.append(("klocek", s * .262, -.10, z + .03, .014, .31, g)); K.append(("klocek", s * .23, -.250, z + .03, .066, .02, g))
        K.append(("klocek", 0, -.250, z + .02, .06, .02, g)); bryla(n, K, m, "glowa", faza=.004)
    elif t == "czapka_z_daszkiem": utnij_wlosy(1.66); bryla(n, [("klocek", 0, .01, 1.735, .57, .54, .22)], m, "glowa", True, .07); bryla(n + "b", [("klocek", 0, -.34, 1.655, .46, .24, .03, 6, 0)], k2, "glowa")
    elif t == "sluchawki": bryla(n, [("walec", s * .315, 0, 1.50, .20, .20, .09, 90, 1) for s in (-1, 1)], k2, "glowa"); bryla(n + "b", [("klocek", .33 * math.cos(a), 0, 1.52 + (.37 + GORA) * math.sin(a), .035, .07, .12, 90 - math.degrees(math.atan2((.37 + GORA) * math.cos(a), -.33 * math.sin(a))), 1) for a in [math.pi * i / 14 for i in range(15)]], m, "glowa")
    elif t == "korona": utnij_wlosy(1.88); bryla(n, [("walec", 0, .01, 1.86 + GORA, .46, .46, .09)] + [("stozek", .19 * math.cos(a), .01 + .19 * math.sin(a), 1.96 + GORA, .10, .10, .13) for a in [math.pi * i / 4 + .39 for i in range(8)]], m, "glowa")
    elif t == "rogi": bryla(n, [("stozek", s * .17, -.05, 1.93 + GORA, .11, .11, .26, s * 18, 1) for s in (-1, 1)], m, "glowa", True)
    elif t == "kocie_uszy": bryla(n, [("stozek", s * .17, -.03, 1.91 + GORA, .19, .09, .20, s * 10, 1) for s in (-1, 1)], m, "glowa"); bryla(n + "b", [("stozek", s * .17, -.062, 1.895 + GORA, .11, .05, .13, s * 10, 1) for s in (-1, 1)], k2, "glowa")
    elif t == "plecak": bryla(n, [("klocek", 0, .235, .97, .42, .18, .46), ("klocek", 0, .34, .87, .30, .06, .20)], m, "tulow", faza=.03); bryla(n + "b", [("klocek", s * .16, 0, .98, .055, .31, .53) for s in (-1, 1)], k2, "tulow")
    elif t == "peleryna": bryla(n, [("klocek", 0, .20, .74, .56, .025, 1.0, 5, 0)], m, "tulow")
    elif t == "krawat": bryla(n, [("klocek", 0, -.150, 1.20, .07, .03, .06), ("klocek", 0, -.148, 1.01, .085, .02, .34)], m, "tulow")
    elif t == "lancuch": bryla(n, [("kula", .13 * math.cos(a), -.152, 1.20 + .13 * math.sin(a), .026, .02, .026) for a in [-math.pi * i / 16 for i in range(17)]] + [("walec", 0, -.158, 1.05, .07, .07, .015, 90, 0)], m, "tulow", True)
    elif t == "maska": bryla(n, [("klocek", 0, -.215, 1.335, .47, .06, .15), ("klocek", 0, -.02, 1.36, .515, .42, .03)], m, "glowa", faza=.02)
    elif t in ("klocek", "kula", "walec", "stozek"):
        ko = d.get("kosc", "glowa")
        if ko not in KOSCI: blad(f"dodatek {nr + 1}: nieznana kosc {ko}, dostepne: {', '.join(KOSCI)}")
        bryla(n, [(t, d.get("x", 0), d.get("y", 0), d["z"], d.get("szer", .1), d.get("gleb", .1), d.get("wys", .1), d.get("obrot", 0), "xyz".index(d.get("os", "z")))], m, ko, t == "kula")
    else: blad(f"dodatek {nr + 1}: nieznany typ {t}, dostepne: {TYPY}")

bpy.ops.wm.save_as_mainfile(filepath=CEL, compress=True, copy=True)

# ---------------- podglad: przod, skos, bok, tyl; po lewej wklejony screen
sc = bpy.context.scene
for o in [o for o in bpy.data.objects if o.type in ("LIGHT", "CAMERA")]: bpy.data.objects.remove(o)
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .68, .9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .9; sc.world = w
for r, e in (((50, 0, -30), 2.6), ((60, 0, 140), 1.0)): l = bpy.data.lights.new("s", "SUN"); l.energy = e; o = bpy.data.objects.new("s", l); o.rotation_euler = [math.radians(v) for v in r]; sc.collection.objects.link(o)
if ARM.users_collection[0].name not in [c.name for c in sc.collection.children_recursive]: sc.collection.children.link(KOL)
cam = bpy.data.objects.new("k", bpy.data.cameras.new("k")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 60; sil = [e.identifier for e in type(sc.render).bl_rna.properties["engine"].enum_items]
sc.render.engine = next(e for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT") if e in sil); sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 420, 640, 100; sc.render.film_transparent = False; sc.render.image_settings.file_format = "PNG"; kl = []
for i, k in enumerate((0, 35, 90, 180)):
    a = math.radians(k); p = Vector((math.sin(a) * 5.0, -math.cos(a) * 5.0, 1.25)); cam.location = p; cam.rotation_euler = (Vector((0, 0, 1.0)) - p).to_track_quat("-Z", "Y").to_euler(); f = os.path.join(KAT, f"_w{i}.png"); sc.render.filepath = f; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f); kl.append(np.array(im.pixels[:], np.float32).reshape(640, 420, 4)); os.remove(f)
if SCR is not None:
    s = SCR[::-1]; h, w_ = s.shape[:2]; sk = min(420 / w_, 640 / h); nw, nh = int(w_ * sk), int(h * sk); t = s[(np.arange(nh) / sk).astype(int)][:, (np.arange(nw) / sk).astype(int)]; b = np.ones((640, 420, 4), np.float32) * .15; b[..., 3] = 1; y, x = (640 - nh) // 2, (420 - nw) // 2; al = t[..., 3:]; b[y:y + nh, x:x + nw, :3] = t[..., :3] * al + b[y:y + nh, x:x + nw, :3] * (1 - al); kl.insert(0, b)
o = np.concatenate(kl, 1); im = bpy.data.images.new("p", o.shape[1], o.shape[0]); im.pixels[:] = o.ravel().tolist(); im.filepath_raw = os.path.join(KAT, NAZWA + "_podglad.png"); im.file_format = "PNG"; im.save()
print("POSTAC OK", CEL, "| podglad:", im.filepath_raw)
