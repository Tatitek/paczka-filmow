---
name: davinci-resolve
description: Montaż w DaVinci Resolve (także w darmowej wersji) dla osób, które mają ten program. Użyj, gdy twórca mówi DaVinci, Resolve, .drp albo chce poprawiać kolory w tym programie.
---

# DaVinci Resolve (nieobowiązkowy)

Najpierw `narzedzia/sprawdz_komputer.ps1`. Darmowa wersja wystarczy.

## Podział pracy
- **Ty**: cięcia, zamazanie prywatnych rzeczy, głos, napisy .srt i plik osi czasu.
- **Twórca w Resolve**: import, podgląd, kolory, ostatnie poprawki, eksport.

## Kolejność
1. Klipy zamień na stałą liczbę klatek, H.264 8 bit, dźwięk 48 kHz, i połóż w `Projekty/<nazwa>/klipy/`. Jeśli Resolve nie pokazuje obrazu, zrób kopie w DNxHR.
2. Zapisz oś czasu jako `Projekty/<nazwa>/os_czasu.xml` (Final Cut Pro 7 XML, `xmeml` w wersji 5): obraz V1, napisy i grafiki V2, głos A1, efekty A2, muzyka A3. Ścieżki do plików pełne, w postaci `file://localhost/C%3A/...`, polskie litery zakodowane procentami.
3. Sprawdź plik: czy poprawnie się wczytuje jako XML, czy każdy klip istnieje i czy suma długości zgadza się z planem.
4. Poproś twórcę, krok po kroku:
   - nowy projekt; w ustawieniach ta sama liczba klatek co w filmie, **zanim** coś zaimportuje, bo później nie da się jej zmienić
   - File → Import → Timeline → `os_czasu.xml`
   - napisy: File → Import → Subtitle → `<nazwa>_napisy.srt`, potem przeciągnij je na oś czasu
5. Zakładka Deliver: MP4, H.264, 1920x1080 (short 1080x1920), dźwięk AAC. Plik do `Zmontowane filmy/`.
6. Gotowy plik sprawdź przez `narzedzia/sprawdz_film.ps1`.

## Pilnuj
- Nazwy w menu zależą od wersji i języka. Gdy twórca czegoś nie widzi, poproś o zrzut ekranu.
- Sterowanie programem z zewnątrz skryptem wymaga płatnej wersji Studio. W darmowej prowadź twórcę krokami.
- Niektóre efekty w darmowej wersji dodają znak wodny. Nie używaj ich.
- Napisy słowo po słowie najłatwiej nałożyć wcześniej przez `narzedzia/napisy.ps1`.
