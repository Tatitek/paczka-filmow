// Napisy słowo po słowie z pliku slowa.txt (przezroczyste tło, 1080x1920).
// Skopiuj do Projekty/<nazwa>/ razem z ae_biblioteka.jsx i slowa.txt. Powstaje napisy.aep z kompozycją NAPISY.
(function () {
    var DIR = new File($.fileName).parent.fsName;
    $.evalFile(new File(DIR + "/ae_biblioteka.jsx"));
    var ROZMIAR = 104, Y = 1270, CZERWONY = [1, 0.23, 0.2];
    app.beginSuppressDialogs();
    try {
        if (app.project.numItems > 0) throw new Error("W After Effects jest otwarty projekt. Najpierw go zapisz i zamknij.");
        var f = new File(DIR + "/slowa.txt"), lista = [], nr = 0;
        if (!f.exists) throw new Error("Brak pliku slowa.txt");
        f.encoding = "UTF-8"; f.open("r");
        while (!f.eof) {
            var w = f.readln().replace(/^\uFEFF/, ""); nr++;
            if (/^\s*(#|$)/.test(w)) continue;
            var p = w.split("|"), a = parseFloat(p[0]), b = parseFloat(p[1]);
            if (p.length < 3 || isNaN(a) || isNaN(b) || b <= a) throw new Error("slowa.txt, wiersz " + nr + " ma zly zapis");
            if (lista.length && a < lista[lista.length - 1].b - 0.001) throw new Error("slowa.txt, wiersz " + nr + " zaczyna sie przed koncem poprzedniego");
            var t = p[2].replace(/^\s+|\s+$/g, ""), wazne = t.charAt(0) == "*";
            lista.push({ a: a, b: b, t: (wazne ? t.substr(1) : t).toUpperCase(), w: wazne });
        }
        f.close();
        if (!lista.length) throw new Error("slowa.txt jest pusty");
        scena("NAPISY", 1080, 1920, 0, lista[lista.length - 1].b + 0.2);
        for (var i = 0; i < lista.length; i++) {
            var s = lista[i], l = napis(s.t, ROZMIAR, s.w ? CZERWONY : BIALY, 540, Y, "C", s.a, s.b, true);
            var pt = l.property("ADBE Text Properties").property("ADBE Text Document"), d = pt.value;
            d.applyStroke = true; d.strokeColor = [0, 0, 0]; d.strokeWidth = ROZMIAR * 0.17; d.strokeOverFill = false; pt.setValue(d);
            var k = Math.min(100, 90000 / szer(l)), q = tr(l, SK); // za szerokie slowo samo sie zmniejsza
            q.setValueAtTime(s.a, [k * 0.7, k * 0.7, 100]); q.setValueAtTime(s.a + 0.08, [k * 1.07, k * 1.07, 100]); q.setValueAtTime(s.a + 0.14, [k, k, 100]);
            l.motionBlur = false;
        }
        app.project.save(new File(DIR + "/napisy.aep"));
        c.openInViewer();
        raport("OK napisow=" + lista.length + " dlugosc=" + c.duration.toFixed(2));
    } catch (e) { raport("BLAD " + e.toString() + " linia " + e.line); }
    app.endSuppressDialogs(false);
})();
