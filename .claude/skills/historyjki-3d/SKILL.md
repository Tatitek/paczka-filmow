---
name: historyjki-3d
description: Pionowe historyjki 3D z klockowymi postaciami, narratorem i napisami słowo po słowie (Shorts, TikTok), robione w Blenderze bez żadnego nagrania. Użyj, gdy twórca mówi historyjka, story, opowieść, animacja 3D, postać, wymyśl pomysł albo podaje pomysł na taki film.
---

# Historyjki 3D

Cały film opisujesz w jednym pliku `ujecia.json`. Skrypt robi z niego obraz, ruch, kamerę, napisy i dźwięk.

**Najpierw** uruchom w tle `narzedzia/pobierz.ps1`. Sprawdzi, czy są ffmpeg i Blender, i pobierze to, czego brakuje. Nie czekaj na niego, w tym czasie wymyślaj pomysł i tekst.

## Kolejność
1. **Pomysł.** Jeśli twórca go nie ma, zaproponuj trzy, każdy w jednym zdaniu, i wskaż najlepszy. Dobry pomysł to **jedna dziwna zasada świata**, którą widać na obrazku: „telefon ładuje się, gdy ktoś się śmieje”, „rośniesz od miłych słów”, „każde kłamstwo robi się coraz cięższym plecakiem”. Wymyślaj własne, nie przerabiaj cudzych filmów.
2. **Tekst** według `szablony/scenariusz.txt`: 10–25 krótkich zdań, 30–60 s. Pokaż i poczekaj na „ok”.
3. **Ujęcia**: `Projekty/<nazwa>/ujecia.json`, wzór w `szablony/historyjka_przyklad.json`. Jedno zdanie = jedno ujęcie.
4. **Próba**: `narzedzia/historyjka.ps1 ... -Proba`. Trwa chwilę i daje `arkusz.jpg`. Obejrzyj go dokładnie i popraw, zanim pokażesz twórcy.
5. **Głos**: każde zdanie jako osobny plik `Projekty/<nazwa>/glos/01.wav`, `02.wav`… w kolejności ujęć. Długość nagrania sama ustawi długość ujęcia i napisy. Skąd wziąć głos: skill `dzwiek-i-glos`.
6. **Podgląd** 540x960: ten sam skrypt bez `-Proba`.
7. Po „renderuj”: `-Wysokosc 1920` w **nowym** folderze. Najpierw zmierz krótki kawałek i podaj godzinę końca.
8. `narzedzia/sprawdz_film.ps1`, potem kopia `film.mp4` do `Zmontowane filmy/<nazwa>.mp4`.

Po zmianie ujęć zawsze podaj nowy folder (`proba2`, `podglad2`), bo gotowe klatki nie są liczone od nowa.

## Budowa historyjki
| Część | Ile | Co |
|---|---|---|
| Hak | 1 zdanie, do 3 s | dziwna zasada i od razu ją widać |
| Świat | 2–4 zdania | jak ludzie z tym żyją, żarty |
| Problem | 1–2 zdania | bohater ma najgorzej ze wszystkich |
| Coraz gorzej | 3–6 zdań | próby i porażki |
| Zwrot | 1–2 zdania | bohater robi coś dobrego albo odważnego |
| Finał | 2–3 zdania | duży obraz i zdanie, które pasuje do początku |

## Pola ujęcia
| Pole | Wartości |
|---|---|
| `tekst` | zdanie lektora, `*słowo*` będzie w kolorze |
| `postacie` | lista, opis niżej |
| `pora` | `dzien`, `wieczor`, `ciemno` (brak prądu), `final` (noc ze światłami); `"miga": true` daje migające światła |
| `plan` | `szeroki`, `sredni`, `polzblizenie`, `zblizenie` |
| `na` | na kogo patrzy kamera (zwykle pierwsza postać; w szerokim i średnim środek grupy) |
| `strona` | kąt kamery w stopniach: 0 z przodu, 40 z prawej, -40 z lewej |
| `kamera`, `ogniskowa` | własna kamera: `[[skąd x,y,z], [dokąd x,y,z]]` |
| `licznik` | `{"kto","od","do","znak","kolor"}`, liczba nad głową; kolory: bialy, zielony, czerwony, zolty, niebieski |
| `przerwa` | sekundy ciszy po zdaniu, np. 0.6 przed zwrotem |
| `czas` | najkrótszy czas ujęcia w sekundach |

Pola postaci:
- `kto`: nazwa pliku z `postacie/`: franek, kacper, marek, ola, olek, zuzia, babcia albo własna
- `x`, `y`: miejsce. x w prawo, y w głąb. Rynek ma od -4 do 4 w obu kierunkach. Między postaciami zostaw co najmniej 1.
- `obrot`: 0 = patrzy w kamerę, dodatni = w prawo ekranu
- `ruch`: stoi, mowi, smieje, macha, idzie, biegnie, skacze, boi, tanczy, wskazuje, siedzi, lezy
- `do`: `[x, y]`, dokąd idzie lub biegnie w tym ujęciu. Ok. 1,3 na sekundę to chód, 3 to bieg.
- `mina`: zwykla, usmiech, strach, zlosc, bol, szok, smutek, zamkniete
- `skala`: rozmiar, np. `1.5`, albo `[1, 2]`, gdy postać rośnie w trakcie

## Własna postać
**Twórca ma screena swojego skina:** wczytaj skill `postac-ze-screena`. **Nie ma:** `postacie/przebierz.py` robi nową z gotowej: inne kolory skóry, koszulki, spodni i włosów. Sposób użycia jest na górze pliku. Zaproponuj to na początku, bo kanał z własnym bohaterem łatwiej zapamiętać. Pokaż obrazek przed użyciem.

## Pilnuj
- Zmiana ujęcia co 1,5–4 s, dwa kolejne nigdy z tym samym planem i kątem.
- Zasada świata widoczna w obrazie w co drugim ujęciu.
- Widać twarz mówiącego. Nic nie zasłania postaci: drzewa, latarnie, inni ludzie.
- Napisy nisko, ale nad opisem aplikacji (ok. 78% wysokości).
- Mina i ruch pasują do zdania.
- Bez krwi, straszenia dzieci i wyśmiewania prawdziwych osób.
- Potrzebny rekwizyt albo nowe miejsce? Dopisz je w kopii `narzedzia/historyjka.py` w folderze projektu, a oryginał zostaw. W kopii popraw `BAZA`, żeby wskazywała główny folder paczki.

## Muzyka i efekty
Skrypt dodaje głos. Jeśli w `dzwieki/` są `whoosh.wav` i `pop.wav` twórcy, użyje ich przy cięciach i licznikach. Sztuczny śmiech z komputera brzmi okropnie, użyj prawdziwego nagrania z dobrą licencją albo nic.
