---
name: capcut
description: Przygotowanie materiałów i montaż w CapCut na komputerze dla osób, które używają tego programu. Użyj, gdy twórca mówi CapCut albo chce sam dokończyć film w prostym programie.
---

# CapCut (nieobowiązkowy)

CapCut nie wczytuje osi czasu z innych programów i nie ma oficjalnego sterowania skryptem. Dlatego Ty przygotowujesz gotowe części, a twórca układa je w programie. Plików projektu CapCuta nie zmieniaj, bo łatwo je zepsuć.

## Co przygotować w `Projekty/<nazwa>/capcut/`
- `01_hak.mp4`, `02_krok1.mp4`…: przycięte, oczyszczone sceny z numerami w kolejności. Ta sama rozdzielczość i liczba klatek, prywatne rzeczy już zamazane.
- `glos.wav`: cały głos w jednym pliku, od zera, dopasowany do scen
- `<nazwa>_napisy.srt`
- grafiki PNG z przezroczystym tłem
- `kolejnosc.txt`: co, od której sekundy i na której ścieżce

Obok daj też cały złożony film, żeby twórca mógł tylko dodać swoje efekty.

## Prowadź krok po kroku
1. Nowy projekt → Importuj → zaznacz wszystkie pliki z folderu.
2. Posortuj po nazwie, zaznacz sceny i przeciągnij na oś czasu.
3. Dodaj `glos.wav` pod spód, od zera.
4. Napisy: w zakładce napisów wybierz import pliku i wskaż .srt.
5. Ustaw proporcje: 16:9 dla filmu, 9:16 dla shortsa.
6. Eksport: 1080p, H.264, MP4, liczba klatek jak w scenach. Plik przenieś do `Zmontowane filmy/`.
7. Sprawdź go przez `narzedzia/sprawdz_film.ps1`.

## Pilnuj
- Nazwy przycisków zmieniają się między wersjami. Gdy twórca czegoś nie widzi, poproś o zrzut ekranu.
- Część efektów, czcionek i funkcji jest tylko w płatnym Pro. Program pokaże to przy eksporcie, więc wybieraj darmowe.
- Muzyka z biblioteki CapCuta może nie mieć licencji na YouTube. Bezpieczniejsza jest Biblioteka audio w YouTube Studio.
- Usuń dodatkową planszę CapCuta na końcu, jeśli się pojawi.
