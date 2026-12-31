// Biblioteka animacji do After Effects. Czasy podajemy w sekundach na osi calego filmu.
// Uzycie: $.evalFile(new File(new File($.fileName).parent.fsName + "/ae_biblioteka.jsx"));
var BIALY = [1, 1, 1], SZARY = [0.66, 0.70, 0.82], FIOLET = [0.49, 0.36, 1], CYJAN = [0.24, 0.80, 1],
    CZERW = [1, 0.27, 0.33], ZIEL = [0.22, 0.86, 0.48], ZOLTY = [1, 0.78, 0.22], CIEMNY = [0.045, 0.05, 0.10];
var FONT = "SegoeUI-Bold", FONT_GRUBY = "SegoeUIBlack";
var POZ = "ADBE Position", SK = "ADBE Scale", OP = "ADBE Opacity", OB = "ADBE Rotate Z";
var c = null, S = 0; // biezaca kompozycja i jej poczatek na osi filmu

// nowa scena: nazwa, szerokosc, wysokosc, start, koniec, kl./s
function scena(nazwa, w, h, a, b, fps) { c = app.project.items.addComp(nazwa, w, h, 1, b - a, fps || 30); c.motionBlur = true; S = a; return c; }
function tr(l, n) { return l.property("ADBE Transform Group").property(n); }
function ease(p) {
    var d = p.value instanceof Array && !p.isSpatial ? p.value.length : 1;
    for (var i = 1; i <= p.numKeys; i++) { var e = []; for (var k = 0; k < d; k++) e.push(new KeyframeEase(0, 75)); p.setTemporalEaseAtKey(i, e, e); }
}
function zakres(l, a, b) { l.startTime = 0; l.inPoint = Math.max(0, a - S); l.outPoint = Math.min(c.duration, b - S); }

// napis: tekst, rozmiar, kolor, x, y, "C" lub "L", start, koniec, gruby
function napis(txt, rozm, kol, x, y, just, a, b, gruby) {
    var l = c.layers.addText(txt), p = l.property("ADBE Text Properties").property("ADBE Text Document"), d = p.value;
    d.resetCharStyle(); d.font = gruby ? FONT_GRUBY : FONT; d.fontSize = rozm; d.applyFill = true; d.fillColor = kol; d.applyStroke = false;
    d.justification = just == "L" ? ParagraphJustification.LEFT_JUSTIFY : ParagraphJustification.CENTER_JUSTIFY; p.setValue(d);
    var r = l.sourceRectAtTime(0, false);
    tr(l, "ADBE Anchor Point").setValue([just == "L" ? r.left : r.left + r.width / 2, -rozm * 0.36]);
    tr(l, POZ).setValue([x, y]); zakres(l, a, b); l.motionBlur = true; l.name = txt.substr(0, 30); return l;
}
function szer(l) { return l.sourceRectAtTime(0, false).width; }

// prostokat: x, y, szer., wys., zaokraglenie, wypelnienie, obrys, grubosc, start, koniec, krycie
function prost(x, y, w, h, r, fill, stroke, sw, a, b, krycie) {
    var l = c.layers.addShape(), v = l.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group").property("ADBE Vectors Group");
    var s = v.addProperty("ADBE Vector Shape - Rect"); s.property("ADBE Vector Rect Size").setValue([w, h]); s.property("ADBE Vector Rect Roundness").setValue(r);
    if (stroke) { var o = v.addProperty("ADBE Vector Graphic - Stroke"); o.property("ADBE Vector Stroke Color").setValue(stroke); o.property("ADBE Vector Stroke Width").setValue(sw); }
    if (fill) { var f = v.addProperty("ADBE Vector Graphic - Fill"); f.property("ADBE Vector Fill Color").setValue(fill); if (krycie) f.property("ADBE Vector Fill Opacity").setValue(krycie); }
    tr(l, POZ).setValue([x, y]); zakres(l, a, b); l.motionBlur = true; return l;
}
// kreska, ktora sie rysuje od czasu od do czasu doo
function linia(pkt, kol, gr, a, b, od, doo) {
    var l = c.layers.addShape(), v = l.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group").property("ADBE Vectors Group"), sh = new Shape();
    sh.vertices = pkt; sh.closed = false; v.addProperty("ADBE Vector Shape - Group").property("ADBE Vector Shape").setValue(sh);
    var e = v.addProperty("ADBE Vector Filter - Trim").property("ADBE Vector Trim End"); e.setValueAtTime(od - S, 0); e.setValueAtTime(doo - S, 100); ease(e);
    var o = v.addProperty("ADBE Vector Graphic - Stroke"); o.property("ADBE Vector Stroke Color").setValue(kol); o.property("ADBE Vector Stroke Width").setValue(gr);
    o.property("ADBE Vector Stroke Line Cap").setValue(2); o.property("ADBE Vector Stroke Line Join").setValue(2);
    tr(l, POZ).setValue([0, 0]); zakres(l, a, b); return l;
}
// --- ruchy
function pop(l, t) { t -= S; var s = tr(l, SK); s.setValueAtTime(t, [0, 0, 100]); s.setValueAtTime(t + 0.23, [109, 109, 100]); s.setValueAtTime(t + 0.37, [100, 100, 100]); ease(s); return l; }
function wjazd(l, t, dx, dy) { t -= S; var p = tr(l, POZ), k = p.value; p.setValueAtTime(t, [k[0] + dx, k[1] + dy, 0]); p.setValueAtTime(t + 0.45, k); ease(p); var o = tr(l, OP); o.setValueAtTime(t, 0); o.setValueAtTime(t + 0.25, 100); return l; }
function wyjdz(l, t) { t -= S; var o = tr(l, OP), v = o.valueAtTime(t - 0.22, false); o.setValueAtTime(t - 0.22, v); o.setValueAtTime(t, 0); return l; }
// --- gotowe elementy
function ptaszek(x, y, r, kol, a, b) { pop(prost(x, y, r * 2, r * 2, r, kol, null, 0, a, b), a); linia([[x - r * 0.42, y + r * 0.02], [x - r * 0.1, y + r * 0.34], [x + r * 0.46, y - r * 0.32]], BIALY, r * 0.2, a + 0.15, b, a + 0.15, a + 0.4); }
function krzyzyk(x, y, r, kol, a, b) { pop(prost(x, y, r * 2, r * 2, r, kol, null, 0, a, b), a); linia([[x - r * 0.36, y - r * 0.36], [x + r * 0.36, y + r * 0.36]], BIALY, r * 0.2, a + 0.12, b, a + 0.12, a + 0.28); linia([[x + r * 0.36, y - r * 0.36], [x - r * 0.36, y + r * 0.36]], BIALY, r * 0.2, a + 0.24, b, a + 0.24, a + 0.4); }
function pigulka(txt, x, y, rozm, kolT, kolP, a, b) { var t = napis(txt, rozm, kolT, x, y, "C", a, b, true), p = prost(x, y, szer(t) + rozm * 1.3, rozm * 1.7, rozm * 0.85, kolP, null, 0, a, b); p.moveAfter(t); pop(t, a); pop(p, a); wyjdz(t, b); wyjdz(p, b); return t; }
function naklejka(txt, x, y, rozm, kolT, kolP, a, b, kat) { var t = napis(txt, rozm, kolT, x, y, "C", a, b, true), p = prost(x, y, szer(t) + rozm, rozm * 1.6, rozm * 0.35, kolP, BIALY, 5, a, b), z = [t, p]; p.moveAfter(t); for (var i = 0; i < 2; i++) { pop(z[i], a); tr(z[i], OB).setValue(kat); wyjdz(z[i], b); } return t; }
// napis lektora na ciemnej karcie; sam sie zmniejsza, gdy jest za szeroki
function podpis(txt, y, a, b, kol, rozm) {
    var x = c.width / 2, r = rozm || 80, mx = c.width * 0.815, t = napis(txt, r, kol || BIALY, x, y, "C", a, b, true);
    if (szer(t) > mx) { r = Math.floor(r * mx / szer(t)); t.remove(); t = napis(txt, r, kol || BIALY, x, y, "C", a, b, true); }
    var p = prost(x, y, szer(t) + 84, 146, 36, CIEMNY, FIOLET, 4, a, b, 94), z = [t, p]; p.moveAfter(t);
    for (var i = 0; i < 2; i++) { var s = tr(z[i], SK), q = a - S; s.setValueAtTime(q, [78, 78, 100]); s.setValueAtTime(q + 0.12, [105, 105, 100]); s.setValueAtTime(q + 0.22, [100, 100, 100]); ease(s); }
    return t;
}
// obraz lub film z dysku; skala w procentach
function obraz(plik, x, y, sk, a, b) { var f = new File(plik); if (!f.exists) throw new Error("Brak pliku: " + plik); var l = c.layers.add(app.project.importFile(new ImportOptions(f))); tr(l, POZ).setValue([x, y]); tr(l, SK).setValue([sk, sk, 100]); zakres(l, a, b); return l; }
function tlo(kol) { var l = c.layers.addSolid(kol, "tlo", c.width, c.height, 1, c.duration); l.moveToEnd(); return l; }
function znakWodny(txt, x, y, krycie) { var l = napis(txt, 40, BIALY, x, y, "C", S, S + c.duration, false); tr(l, OP).setValue(krycie || 30); l.name = "ZNAK WODNY"; return l; }

// zwraca liste bledow w wyrazeniach wszystkich kompozycji
function bledyWyrazen() {
    var zle = [];
    function idz(g, n) { for (var k = 1; k <= g.numProperties; k++) { var q = g.property(k); if (q.propertyType == PropertyType.PROPERTY) { if (q.canSetExpression && q.expressionError) zle.push(n + "/" + q.name); } else idz(q, n); } }
    for (var i = 1; i <= app.project.numItems; i++) { var it = app.project.item(i); if (it instanceof CompItem) for (var j = 1; j <= it.numLayers; j++) idz(it.layer(j), it.layer(j).name); }
    return zle;
}
// wynik dla narzedzia uruchom_w_ae.ps1
function raport(s) { var f = new File("C:/Users/Public/claude_ae/log.txt"); if (!f.parent.exists) return; f.encoding = "UTF-8"; f.open("w"); f.write(s); f.close(); }
