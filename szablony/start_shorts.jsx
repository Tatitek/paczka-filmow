// Przykładowy short: 1080x1920, 30 kl./s, 8 s. Skopiuj razem z ae_biblioteka.jsx do folderu filmu i zmień teksty.
(function () {
    var DIR = new File($.fileName).parent.fsName;
    $.evalFile(new File(DIR + "/ae_biblioteka.jsx"));
    app.beginSuppressDialogs();
    try {
        if (app.project.numItems > 0) throw new Error("W After Effects jest otwarty projekt. Najpierw go zapisz i zamknij.");
        scena("SHORT", 1080, 1920, 0, 8);
        tlo([0.03, 0.04, 0.09]);

        // 1. problem
        naklejka("PROBLEM", 540, 520, 96, BIALY, CZERW, 0, 2.5, -5);
        podpis("Też to masz?", 1330, 0.1, 2.5);

        // 2. rozwiązanie
        pigulka("ROZWIĄZANIE", 540, 420, 84, CIEMNY, ZIEL, 2.6, 5.4);
        var lista = ["Pierwsza rzecz", "Druga rzecz", "Trzecia rzecz"];
        for (var i = 0; i < 3; i++) {
            var y = 700 + i * 130, t = 2.9 + i * 0.6;
            ptaszek(190, y, 40, ZIEL, t, 5.4);
            wyjdz(wjazd(napis(lista[i], 64, BIALY, 270, y, "L", t, 5.4, true), t, 90, 0), 5.4);
        }
        podpis("Zrób to w 3 krokach", 1330, 2.7, 5.4, ZOLTY);

        // 3. zakończenie: kieruj na kanał
        wjazd(napis("CAŁY FILM", 120, BIALY, 540, 700, "C", 5.5, 8, true), 5.5, 0, -80);
        podpis("jest na moim kanale", 1000, 5.8, 8, ZOLTY);
        pigulka("@TwojKanal", 540, 1300, 80, CIEMNY, ZOLTY, 6.2, 8);

        znakWodny("@TwojKanal", 540, 180, 30);
        var zle = bledyWyrazen();
        app.project.save(new File(DIR + "/short.aep"));
        c.openInViewer();
        raport("OK warstwy=" + c.numLayers + " bledy_wyrazen=" + zle.length);
    } catch (e) { raport("BLAD " + e.toString() + " linia " + e.line); }
    app.endSuppressDialogs(false);
})();
