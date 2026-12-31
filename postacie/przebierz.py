# Robi nowa postac z gotowej: inne kolory skory, ubran i wlosow.
# blender -b --factory-startup -P przebierz.py -- <z kogo> <nowa nazwa> skora=#E8B48C koszulka=#2F6FED spodnie=#22252E wlosy=#5A3218
# Przyklad: ... -- franek bohater koszulka=#2F6FED wlosy=#1E1A18     (podaj tylko to, co chcesz zmienic)
import bpy, os, sys
TU = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index("--") + 1:]; Z, NOWA = A[:2]; K = dict(q.split("=") for q in A[2:])
cel = os.path.join(TU, NOWA + ".blend"); zrodlo = os.path.join(TU, Z + ".blend")
if not os.path.exists(zrodlo): sys.exit("BLAD: nie ma postaci " + Z)
if os.path.exists(cel): sys.exit("BLAD: postac " + NOWA + " juz istnieje, podaj inna nazwe")
if set(K) - {"skora", "koszulka", "spodnie", "wlosy"}: sys.exit("BLAD: mozna zmienic tylko skora, koszulka, spodnie, wlosy")


def lin(h):
    h = h.lstrip("#"); v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]


bpy.ops.wm.open_mainfile(filepath=zrodlo)
for co, m in (("skora", "skora_m"), ("koszulka", "koszulka"), ("spodnie", "spodnie")):
    if co in K:
        nt = bpy.data.materials[m].node_tree; w = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
        for l in list(w.links): nt.links.remove(l)                 # paski znikaja, zostaje jeden kolor
        w.default_value = (*lin(K[co]), 1)
if "wlosy" in K:
    n = lin(K["wlosy"])
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("wlosy") and "kolor" in o.data.color_attributes:
            d = o.data.color_attributes["kolor"].data; j = [max(q.color[:3]) for q in d]; sr = sum(j) / len(j) or 1
            for q, x in zip(d, j): q.color = [min(1, c * x / sr) for c in n] + [1]
bpy.ops.wm.save_as_mainfile(filepath=cel, compress=True); print("POSTAC OK", NOWA)
