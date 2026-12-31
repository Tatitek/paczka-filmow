# Silnik historyjek 3D: czyta plik .json z ujeciami i robi z niego klatki, dzwiek i napisy.
# Uruchamiaj przez narzedzia\historyjka.ps1. Opis pol jest w skillu historyjki-3d.
# blender -b --factory-startup -P historyjka.py -- <ujecia.json> <folder> <wysokosc> <co ktora klatka> <czesc/ile>
import sys; sys.dont_write_bytecode = True
import bpy, bmesh, json, math, os, random, re, sys, wave
import numpy as np
from mathutils import Vector, Matrix
BAZA = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path += [os.path.join(BAZA, "miejsca"), os.path.join(BAZA, "postacie")]
import rynek, postac_api as P
A = sys.argv[sys.argv.index("--") + 1:]; PLIK, OUT, WYS, KROK = A[0], A[1], int(A[2]), int(A[3]); CZ, ILE = map(int, A[4].split("/"))
DANE = json.load(open(PLIK, encoding="utf-8-sig")); UJ = DANE["ujecia"]; FPS = DANE.get("fps", 30); SR = 48000; sin, cos, pi = math.sin, math.cos, math.pi
GLOS = os.path.join(os.path.dirname(os.path.abspath(PLIK)), "glos"); os.makedirs(os.path.join(OUT, "klatki"), exist_ok=True)
RUCHY = ("stoi", "mowi", "smieje", "macha", "idzie", "biegnie", "skacze", "boi", "tanczy", "wskazuje", "lezy", "siedzi")


def wczytaj(p):
    with wave.open(p) as w: a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; ch, sr = w.getnchannels(), w.getframerate()
    a = a.reshape(-1, ch).mean(1); return np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a).astype(np.float32)


# ---------------- czasy: nagranie glos/01.wav, 02.wav... wyznacza dlugosc ujecia, inaczej pole "czas" albo liczba slow
k = 0; GL = []
for i, u in enumerate(UJ, 1):
    p = os.path.join(GLOS, f"{i:02d}.wav"); g = None
    if os.path.exists(p):
        g = wczytaj(p); z = np.nonzero(np.abs(g) > .012)[0]
        if len(z): g = g[max(0, z[0] - 960):z[-1] + 2880]
    GL.append(g); mowa = len(g) / SR if g is not None else max(1.0, len(u.get("tekst", "").split()) / 2.5)
    u["mowa"] = mowa; u["n"] = round((max(u.get("czas", 0), mowa + .12) + u.get("przerwa", 0)) * FPS); u["k0"] = k; k += u["n"]
    for q in u["postacie"]:
        if q.get("ruch", "stoi") not in RUCHY: sys.exit(f"BLAD ujecie {i}: nieznany ruch {q['ruch']}, dostepne: {', '.join(RUCHY)}")
        if q.get("mina", "zwykla") not in P.MINY: sys.exit(f"BLAD ujecie {i}: nieznana mina {q['mina']}, dostepne: {', '.join(P.MINY)}")
        if not os.path.exists(os.path.join(BAZA, "postacie", q["kto"] + ".blend")): sys.exit(f"BLAD ujecie {i}: nie ma postaci {q['kto']}")
RAZEM = k

if CZ == 0:                                                       # napisy i dzwiek robi tylko pierwsza czesc
    L = ["# start | koniec | tekst"]
    for u in UJ:
        s = u.get("tekst", "").split(); w = [len(re.sub(r"\W", "", x)) + 1.6 + (3 if x[-1] in ".?!" else 1.5 if x[-1] == "," else 0) for x in s]; t = u["k0"] / FPS
        for x, q in zip(s, w): e = t + u["mowa"] * q / sum(w); L.append(f"{t:.2f} | {e:.2f} | {'*' if '*' in x else ''}{re.sub(r'[*.,!?:;]', '', x).upper()}"); t = e
    open(os.path.join(OUT, "slowa.txt"), "w", encoding="utf-8").write("\n".join(L))
    m = np.zeros(int((RAZEM / FPS + .05) * SR), np.float32); wh, po = (wczytaj(q) if os.path.exists(q) else np.zeros(1, np.float32) for q in (os.path.join(BAZA, "dzwieki", n) for n in ("whoosh.wav", "pop.wav")))      # wlasne dzwieki, nieobowiazkowe

    def dodaj(a, t, g): i = max(0, int(t * SR)); a = a[:len(m) - i]; m[i:i + len(a)] += a * g
    for u, g in zip(UJ, GL):
        t = u["k0"] / FPS
        if t: dodaj(wh, t - .12, .30)
        if "licznik" in u: dodaj(po, t + .25, .5)
        if g is not None: dodaj(g, t, .9)
    m *= .85 / max(.05, np.abs(m).max())
    with wave.open(os.path.join(OUT, "dzwiek.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    print("HISTORYJKA czas", round(RAZEM / FPS, 1), "s, klatek", RAZEM, "glos:", sum(g is not None for g in GL), "z", len(UJ))

# ---------------- scena
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; SW = rynek.buduj(); LUDZIE = {}
for im in sorted({q["kto"] for u in UJ for q in u["postacie"]}):
    a = P.wstaw(os.path.join(BAZA, "postacie", im + ".blend")); a.name = im; LUDZIE[im] = (a, [o for o in bpy.data.objects if o.parent == a], len(LUDZIE) * 1.7)
KAM = bpy.data.objects.new("kam", bpy.data.cameras.new("kam")); sc.collection.objects.link(KAM); sc.camera = KAM; KAM.data.clip_end = 200
sil = [e.identifier for e in type(sc.render).bl_rna.properties["engine"].enum_items]; sc.render.engine = next(e for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT") if e in sil)
sc.render.resolution_y = WYS; sc.render.resolution_x = round(WYS * 9 / 16 / 2) * 2; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 95; sc.eevee.taa_render_samples = 16


TW = bpy.data.lights.new("twarz", "POINT"); TW.shadow_soft_size = .6; TW.color = (1, .93, .86); TWO = bpy.data.objects.new("twarz", TW); sc.collection.objects.link(TWO)      # doswietla twarze po zmroku


def gl(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def mix(a, b, u): return a + (b - a) * u
def suma(*D): return {x: tuple(sum(d.get(x, (0, 0, 0))[i] for d in D) for i in range(3)) for x in set().union(*D)}


def tekst3d(m, gr, odst=0):
    c = bpy.data.curves.new("licznik", "FONT"); c.font = bpy.data.fonts.load(rynek.CZCIONKA, check_existing=True); c.align_x = c.align_y = "CENTER"; c.size = .34; c.extrude = gr; c.offset = odst; c.materials.append(m)
    o = bpy.data.objects.new("licznik", c); sc.collection.objects.link(o); o.visible_shadow = False; return o


KOL = dict(bialy=(1, 1, 1), zielony=(.05, .8, .15), czerwony=(.95, .04, .03), zolty=(1, .7, .03), niebieski=(.03, .5, 1)); M_L = rynek.mat("licz", (1, 1, 1), .5, .9); LI, LO = tekst3d(M_L, .012), tekst3d(rynek.mat("licz_o", (0, 0, 0), .6), .004, .022)


def ruch(r, t, f):
    """Poza, podniesienie nad ziemie i pochylenie calej postaci w chwili t."""
    zyje = {"tulow": (sin(t * 2.3 + f), .8 * sin(t * 1.3 + f), 0), "glowa": (1.5 * sin(t * 1.9 + f), 2 * sin(t * 1.1 + f), 4 * sin(t * .9 + f))}; stoi = {"ramie.L": (0, -4, 0), "ramie.R": (0, 4, 0), "przedramie.L": (-13, 0, 0), "przedramie.R": (-13, 0, 0)}
    s = sin(t * 9 + f)
    if r == "mowi": return suma(stoi, zyje, {"ramie.R": (-22 + 10 * sin(t * 3.1), 0, 0), "przedramie.R": (-55 + 18 * sin(t * 4.3), 0, 0), "glowa": (3 * sin(t * 6), 0, 0)}), 0, 0
    if r == "smieje": q = sin(t * 19 + f); return suma(zyje, {"ramie.L": (-30, 8, 0), "ramie.R": (-30, -8, 0), "przedramie.L": (-85, 0, 25), "przedramie.R": (-85, 0, -25), "tulow": (7 + 5 * sin(t * 2.6 + f) + 2.6 * q, 0, 0), "glowa": (-8 - 3 * q, 4 * sin(t * 2), 0)}), .011 * (1 + q), 0
    if r == "macha": return suma(zyje, {"ramie.L": (0, -6, 0), "ramie.R": (0, 150, 0), "przedramie.R": (0, -22 + 24 * s, 0)}), 0, 0
    if r == "skacze": h = abs(sin(t * 5 + f)); return suma(zyje, {"ramie.L": (0, -120 - 25 * h, 0), "ramie.R": (0, 120 + 25 * h, 0), "udo.L": (-14 * h, 0, 0), "udo.R": (-14 * h, 0, 0), "lydka.L": (26 * h, 0, 0), "lydka.R": (26 * h, 0, 0)}), .22 * h, 0
    if r == "boi": d = 1.6 * sin(t * 46 + f); return suma(zyje, P.POZY["szok"], {"tulow": (0, d, 0), "glowa": (0, -d, 0)}), 0, 0
    if r == "tanczy": q = sin(t * 6.6 + f); return suma(zyje, {"tulow": (0, 9 * q, 12 * q), "ramie.L": (-20, -75 - 45 * q, 0), "ramie.R": (-20, 75 - 45 * q, 0), "przedramie.L": (-40, 0, 0), "przedramie.R": (-40, 0, 0), "udo.L": (-20 * max(0, q), 0, 0), "lydka.L": (36 * max(0, q), 0, 0), "udo.R": (-20 * max(0, -q), 0, 0), "lydka.R": (36 * max(0, -q), 0, 0)}), .02 * abs(q), 0
    if r == "wskazuje": return suma(zyje, P.POZY["wskazuje"]), 0, 0
    if r == "siedzi": return suma(zyje, P.POZY["siedzi"]), -.13, 0
    if r == "lezy": return suma({"glowa": (2 * sin(t * 2), 0, 0), "ramie.L": (0, -35, 0), "ramie.R": (0, 35, 0)}), .16, -90
    return suma(stoi, zyje), 0, 0


def krok(droga, A):
    f = droga / 1.22 * 2 * pi; s, c = sin(f), cos(f)              # nogi licza sie z drogi, wiec stopy sie nie slizgaja
    return {"udo.L": (A * s, 0, 0), "udo.R": (-A * s, 0, 0), "lydka.L": (6 + 42 * max(0, -c) * A / 28, 0, 0), "lydka.R": (6 + 42 * max(0, c) * A / 28, 0, 0), "ramie.L": (-A * .9 * s, -4, 0), "ramie.R": (A * .9 * s, 4, 0), "przedramie.L": (-24 - A * .6, 0, 0), "przedramie.R": (-24 - A * .6, 0, 0), "tulow": (3 + (A - 28) * .5, 0, 3 * s)}, .028 * c * c


MINA_R = dict(smieje="usmiech", skacze="usmiech", tanczy="usmiech", macha="usmiech", boi="strach")


def ustaw(u, t):
    d = u["n"] / FPS; x = t / d; gdzie = {}
    for a, ob, f in LUDZIE.values():
        for o in ob: o.hide_render = True
    for q in u["postacie"]:
        a, ob, f = LUDZIE[q["kto"]]; r = q.get("ruch", "stoi"); X, Y = q.get("x", 0), q.get("y", 0); rot = q.get("obrot", 0); m = q.get("mina") or MINA_R.get(r, "zwykla")
        if "do" in q:
            dx, dy = q["do"][0] - X, q["do"][1] - Y; dl = math.hypot(dx, dy)
            if "obrot" not in q and dl: rot = math.degrees(math.atan2(dx, -dy))
            po, z = krok(dl * x, 42 if r == "biegnie" else 28); X += dx * x; Y += dy * x; tyl = 0
        else: po, z, tyl = ruch("stoi" if r in ("idzie", "biegnie") else r, t, f)
        if r == "mowi" and t < u["mowa"]: m = "usmiech" if sin(t * 21) + .6 * sin(t * 34 + 1) > 0 else m
        if m in ("zwykla", "smutek", "strach") and (t + f) % 2.6 < .11: m = "zamkniete"
        s = q.get("skala", 1); s = mix(s[0], s[1], gl((x - .15) / .6)) if isinstance(s, list) else s
        P.poza(a, po); P.mina(a, m); a.location = (X, Y, q.get("z", 0) + z * s); a.rotation_euler = (math.radians(tyl), 0, math.radians(rot)); a.scale = (s,) * 3; gdzie[q["kto"]] = (Vector((X, Y, q.get("z", 0))), s)
        for o in ob: o.hide_render = False
    moc = 1 if not u.get("miga") else (.15 if sin(t * 40) > .2 else 1); rynek.swiat(SW, u.get("pora", "dzien"), moc)
    kto = u.get("na") or u["postacie"][0]["kto"]; c, s = gdzie[kto]; sk = next(q.get("skala", 1) for q in u["postacie"] if q["kto"] == kto); s = max(.85, min(1.5, max(sk) if isinstance(sk, list) else sk))      # stala skala kadru, zeby bylo widac rosniecie
    if "na" not in u and u.get("plan") in ("szeroki", "sredni"): c = sum((g[0] for g in gdzie.values()), Vector()) / len(gdzie)
    kt = math.radians(u.get("strona", 12))
    odl, ogn, wys, gora = {"szeroki": (7.2, 34, 1.15, .75), "sredni": (4.6, 42, 1.05, .35), "polzblizenie": (3.4, 48, 1.30, .15), "zblizenie": (2.5, 60, 1.50, .05)}[u.get("plan", "polzblizenie")]
    if "kamera" in u: po = Vector(u["kamera"][0]); ce = Vector(u["kamera"][1])
    else: ce = c + Vector((0, 0, wys * s)); po = ce + Vector((sin(kt) * odl * s, -cos(kt) * odl * s, gora * s)) * mix(1, .88, gl(x))
    KAM.data.lens = u.get("ogniskowa", ogn); po = po + Vector((.012 * sin(t * 1.7), 0, .010 * sin(t * 2.3))) * odl / 3; po.z = max(.25, po.z); po.y = max(-7.4, po.y) if "kamera" not in u else po.y; KAM.location = po; TW.energy = {"dzien": 0, "wieczor": 9, "ciemno": 9, "final": 13}[u.get("pora", "dzien")] * (po - ce).length ** 2; TWO.location = po + Vector((-.6, 0, .7)); KAM.rotation_euler = (ce - po).to_track_quat("-Z", "Y").to_euler()
    LI.hide_render = LO.hide_render = "licznik" not in u
    if "licznik" in u:
        l = u["licznik"]; v = mix(l.get("od", 0), l.get("do", 100), gl((x - .15) / .65)); LI.data.body = LO.data.body = f"{round(v)}{l.get('znak', '')}"; rynek.emisja(M_L, .9, KOL[l.get("kolor", "bialy")])
        c, s = gdzie[l.get("kto", kto)]; e = KAM.rotation_euler; g = c + Vector((0, 0, 2.25 * s)); w = (po - g).length * KAM.data.lens and (po - g).length * 42 / KAM.data.lens / 4.6; w = max(.5, w)
        LI.matrix_world = Matrix.LocRotScale(g, e, Vector((w,) * 3)); LO.matrix_world = Matrix.LocRotScale(g - e.to_matrix() @ Vector((0, 0, .02 * w)), e, Vector((w,) * 3))


kl = list(range(0, RAZEM, KROK)); kl = kl[len(kl) * CZ // ILE:len(kl) * (CZ + 1) // ILE]; zrob = 0
for k in kl:
    p = os.path.join(OUT, "klatki", f"f_{k:05d}.jpg")
    if os.path.exists(p): continue
    u = next(q for q in reversed(UJ) if q["k0"] <= k); ustaw(u, (k - u["k0"]) / FPS); sc.render.filepath = p; bpy.ops.render.render(write_still=True); zrob += 1
print("KLATKI OK", zrob)
