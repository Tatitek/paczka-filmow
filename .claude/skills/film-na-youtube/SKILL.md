---
name: film-na-youtube
description: Montaż poziomego filmu na YouTube z nagrań twórcy (poradnik, recenzja, vlog, gameplay, pokaz ekranu). Użyj, gdy twórca mówi zmontuj, zrób film, przytnij, wytnij ciszę albo wrzucił nagranie.
---

# Film na YouTube (1920x1080, 30 kl./s; 60 kl./s dla gier nagranych w 60)

## Kolejność
1. **Obejrzyj cały materiał** z `Filmy do montażu/`. Zrób arkusz klatek co 1–2 s i zapisz w `Projekty/<nazwa>/notatki.md`: co jest w której sekundzie, gdzie jest cisza, gdzie widać prywatne rzeczy.
2. **Plan w 5–8 punktach** z czasami. Pokaż i poczekaj na „ok”.
3. **Głos**: jeśli twórca mówi w nagraniu, zostaw jego głos. Jeśli film potrzebuje lektora, napisz tekst według `szablony/scenariusz.txt` i użyj skilla `dzwiek-i-glos`. Czasy zdań wyznaczają długość scen.
4. **Klipy**: wytnij pomyłki i ciszę powyżej ok. 0,6 s (zostaw 0,15–0,25 s oddechu), przyspiesz nudne fragmenty z podpisem „PRZYSPIESZONE”, zamaż prywatne dane przez `narzedzia/zamaz.ps1`.
5. **Złóż film** w ffmpeg. Gdy twórca woli swój program: skill `capcut`, `davinci-resolve` albo `adobe`.
6. **Napisy i znak wodny**: `narzedzia/napisy.ps1`, wzór w `szablony/slowa.txt`.
7. **Podgląd** 960x540, poprawki, a po „renderuj” pełna jakość do `Zmontowane filmy/`.
8. **Sprawdź** przez `narzedzia/sprawdz_film.ps1` i obejrzyj klatki.
9. **Do publikacji**: `miniaturka`, `opis-i-publikacja`.

## Budowa poradnika
| Część | Czas | Co |
|---|---|---|
| Hak | 0–10 s | problem widza albo gotowy efekt |
| Co z tego będzie | ~20 s | trzy konkrety |
| Wymagania i koszt | ~20 s | uczciwie, także komu nie zadziała |
| Kroki | większość | numer kroku na ekranie, ramka na klikanym miejscu |
| Efekt | ~10 s | wynik na żywo |
| Koniec | ~15 s | uwagi i pytanie do widzów |

Vlog i gameplay: najlepszy moment na początek (5–8 s), potem historia po kolei, bez długich powitań.

## Pilnuj
- Coś zmienia się na ekranie co 3–6 s: cięcie, przybliżenie, napis albo ramka.
- Płynne przybliżenia i cięcia. Mocne trzęsienie obrazu męczy.
- Tekst na ekranie zgadza się z głosem i pojawia się w tej samej chwili.
- Każdy krok da się powtórzyć bez pomocy. Czegoś brakuje w nagraniu? Napisz twórcy dokładnie, co dograć.
- Wszystkie klipy przed łączeniem sprowadź do tej samej rozdzielczości, liczby klatek i dźwięku 48 kHz, inaczej głos się rozjedzie.
- Nagranie ze zmienną liczbą klatek (OBS, telefon) najpierw zamień na stałą.
- Czarne pasy przytnij.

## Długa praca
Dziel film na sceny i renderuj je osobno do `Projekty/<nazwa>/klipy/`. Gotowych nie licz od nowa. Przed startem zmierz krótki kawałek i podaj godzinę końca.
