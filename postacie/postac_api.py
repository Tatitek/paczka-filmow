# Pomocnik do scen: wstawia postac, ustawia pozy i miny, robi klatki kluczowe.
#   import sys; sys.path.append(r"...\postacie"); import postac_api as P
#   b = P.wstaw(r"...\postacie\franek.blend", (0, 0, 0), obrot=0)
#   P.poza(b, {"ramie.R": (-150, 0, 0), "glowa": (0, 0, 20)}, klatka=1); P.mina(b, "szok", klatka=1)
# Obroty w stopniach wokol osi swiata, gdy postac patrzy w kamere (-Y):
#   x ujemne = konczyna do przodu / glowa w tyl, y = na bok, z = skret.
import bpy, math
from mathutils import Euler, Matrix

MINY = dict(zwykla=0, usmiech=1, strach=2, zlosc=3, bol=4, szok=5, smutek=6, zamkniete=7)
POZY = {
    "stoi": {"ramie.L": (0, -4, 0), "ramie.R": (0, 4, 0)},
    "macha": {"ramie.L": (0, -6, 0), "ramie.R": (0, 158, 0), "przedramie.R": (0, -28, 0), "glowa": (0, 6, 0)},
    "szok": {"ramie.L": (-28, -48, 0), "ramie.R": (-28, 48, 0), "przedramie.L": (-95, 0, 0), "przedramie.R": (-95, 0, 0), "tulow": (-8, 0, 0), "glowa": (-6, 0, 0)},
    "biegnie": {"tulow": (14, 0, 0), "ramie.L": (-62, 0, 0), "przedramie.L": (-85, 0, 0), "ramie.R": (52, 0, 0), "przedramie.R": (-85, 0, 0), "udo.L": (38, 0, 0), "lydka.L": (62, 0, 0), "udo.R": (-62, 0, 0), "lydka.R": (48, 0, 0)},
    "siedzi": {"udo.L": (-90, 0, 0), "udo.R": (-90, 0, 0), "lydka.L": (90, 0, 0), "lydka.R": (90, 0, 0), "ramie.L": (-25, -6, 0), "ramie.R": (-25, 6, 0)},
    "wskazuje": {"ramie.L": (0, -4, 0), "ramie.R": (-88, 0, 0), "glowa": (0, 0, -4)},
}


def wstaw(plik, miejsce=(0, 0, 0), obrot=0.0, nazwa=None):
    """Dolacza postac z pliku .blend i zwraca jej szkielet."""
    with bpy.data.libraries.load(plik) as (zr, do):
        do.collections = [c for c in zr.collections if c == "POSTAC"]
    k = do.collections[0]
    bpy.context.scene.collection.children.link(k)
    arm = next(o for o in k.objects if o.type == "ARMATURE")
    if nazwa: k.name = arm.name = nazwa
    arm.location = miejsce; arm.rotation_euler = (0, 0, math.radians(obrot))
    return arm


def obroc(arm, kosc, x=0, y=0, z=0):
    pb = arm.pose.bones[kosc]; m = pb.bone.matrix_local.to_3x3()
    r = Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_matrix()
    pb.rotation_mode = "XYZ"; pb.rotation_euler = (m.inverted() @ r @ m).to_euler("XYZ", pb.rotation_euler)
    return pb


def poza(arm, co, klatka=None):
    """co = nazwa z POZY albo slownik {kosc: (x, y, z)}. Pozostale kosci wracaja do zera."""
    co = POZY[co] if isinstance(co, str) else co
    for b in arm.pose.bones:
        obroc(arm, b.name, *co.get(b.name, (0, 0, 0)))
        if klatka is not None: b.keyframe_insert("rotation_euler", frame=klatka)


def _krzywe(akcja):
    if hasattr(akcja, "fcurves"): return list(akcja.fcurves)
    return [k for w in akcja.layers for p in w.strips for t in p.channelbags for k in t.fcurves]


def mina(arm, nazwa, klatka=None):
    arm["mina"] = MINY[nazwa] if isinstance(nazwa, str) else int(nazwa)
    if klatka is not None:
        arm.keyframe_insert('["mina"]', frame=klatka)
        for k in _krzywe(arm.animation_data.action):      # mina zmienia sie skokowo, bez min posrednich
            if k.data_path == '["mina"]':
                for p in k.keyframe_points: p.interpolation = "CONSTANT"
    arm.update_tag()
