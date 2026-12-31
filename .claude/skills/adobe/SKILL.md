---
name: adobe
description: Montaż w After Effects i Premiere Pro dla osób, które mają te programy. Użyj tylko, gdy twórca prosi o After Effects, Premiere, projekt .aep lub .prproj.
---

# After Effects i Premiere (nieobowiązkowe)

Najpierw `narzedzia/sprawdz_komputer.ps1`. Bez Adobe zrób film w ffmpeg.

## After Effects
- Pisz skrypty `.jsx` i uruchamiaj je przez `narzedzia/uruchom_w_ae.ps1 -Skrypt "..."`. Działają w osobnej kopii bez okna, więc otwarty projekt twórcy zostaje nietknięty.
- Pliki `.jsx` z polskimi znakami zapisuj jako UTF-8 z BOM.
- `szablony/ae_biblioteka.jsx`: gotowe animacje. `szablony/start_shorts.jsx`: pusty pionowy projekt. `szablony/napisy_slowa.jsx`: napisy słowo po słowie.
- Napis pojawia się przez skalę 80 → 106 → 100 w ok. 0,2 s. Przybliżenia z wygładzeniem (Easy Ease).
- Przed większą zmianą zapisz kopię projektu.
- Render po zgodzie: `narzedzia/renderuj_ae.ps1 -Projekt -Kompozycja -Wynik`.

## Premiere Pro
- Oś czasu przygotuj jako plik XML (Final Cut Pro XML) i poproś twórcę: Plik → Importuj.
- Osobne ścieżki: obraz, animacje, głos, efekty, muzyka.
- Klipy wcześniej zamień na stałą liczbę klatek.
- Eksport: H.264, 1080p, VBR 16–20 Mb/s, dźwięk 48 kHz.

Oddaj też projekt i powiedz, gdzie leży.
