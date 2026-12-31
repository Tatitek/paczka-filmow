---
name: dzwiek-i-glos
description: Głos, lektor, muzyka, efekty dźwiękowe, głośność i napisy .srt do filmu lub historyjki. Użyj, gdy film potrzebuje lektora, muzyki, dźwięków, usunięcia szumu albo wyrównania głośności.
---

# Dźwięk i głos

Nie słyszysz dźwięku. Mierz go, a na końcu poproś twórcę o odsłuch i podaj sekundy, które warto sprawdzić.

## Skąd głos
1. **Własny głos twórcy**: najlepszy dla kanału. Wystarczy telefon w cichym pokoju.
2. **Generator głosu**: twórca sam loguje się i generuje, a plik wrzuca do `Filmy do montażu/`. Sprawdź aktualny plan: darmowe często wymagają podania źródła albo nie pozwalają zarabiać.
3. **Głos próbny**: `narzedzia/glos_probny.ps1`, za darmo z Windows. Tylko do ustawienia tempa przed prawdziwym głosem.

Najpierw zatwierdzony tekst, potem nagranie. Licz ok. 2,5 słowa na sekundę. Skróty zapisz tak, jak mają brzmieć. Nie używaj głosu podrabiającego prawdziwą osobę.

## Dopasowanie do głosu
- Głosu nie zmieniaj, chyba że twórca o to poprosi.
- Jeden długi plik podziel na zdania po ciszy (`silencedetect`). Ciche słowa łatwo pominąć, więc sprawdź kilka progów, np. −35, −46 i −52 dB, i porównaj liczbę odcinków z liczbą zdań.
- Do historyjki zapisz zdania jako `glos/01.wav`, `02.wav`… (WAV, 16 bit).
- Obraz i napisy dopasuj do głosu, nie odwrotnie.

## Efekty i muzyka
- `dzwieki/` jest na własne dźwięki twórcy. Dobre źródła: Biblioteka audio w YouTube Studio albo inne z licencją pozwalającą na użycie w filmach. Pobieraj po zgodzie i zapisz źródło.
- Whoosh ok. 0,1 s przed cięciem, pop przy napisie, klik przy kliknięciu. Nie na każde cięcie.
- Pod mówionym słowem ścisz efekty. Muzykę ścisz pod głosem o ok. 12–18 dB, na końcu wycisz. Zapytaj, czy w ogóle ma być.

## Głośność
- Cały film ok. **−14 do −16 LUFS**, szczyt poniżej **−1 dB**. Użyj `loudnorm` w dwóch przebiegach.
- Szum tła usuwaj delikatnie (`afftdn`). Za mocno i głos brzmi jak z puszki.
- Zmierz wynik przez `narzedzia/sprawdz_film.ps1`.

## Napisy .srt
UTF-8, czasy z prawdziwego nagrania, najwyżej 2 linie po ok. 40 znaków, liczby zapisane normalnie („89 zł”).
