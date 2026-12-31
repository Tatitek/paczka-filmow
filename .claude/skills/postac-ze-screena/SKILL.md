---
name: postac-ze-screena
description: Robi postać 3D do historyjek ze screena skina (Roblox i podobne klockowe postacie), z fryzurą, kolorami, wzorami z ubrań i dodatkami. Użyj, gdy twórca wysyła screena, zdjęcie skina, mówi „mój skin”, „moja postać”, „zrób mnie w 3D” albo chce własnego bohatera.
---

# Postać ze screena

Wynik to `postacie/<nazwa>.blend`. W historyjce używasz jej tak samo jak gotowych: `"kto": "<nazwa>"`.

## Kolejność
1. **Screen jako plik.** Potrzebny jest plik png albo jpg, bo skrypt bierze z niego kolory i wzory. Jeśli obrazek wklejony w rozmowie ma podaną ścieżkę, skopiuj go do `Projekty/<nazwa>/skin.png`. Jeśli ścieżki nie ma, poproś o wrzucenie screena do folderu `postacie`.
   Najlepszy screen: postać z przodu, cała, stoi prosto, jasne światło.
2. **Obejrzyj screen** i wypisz: fryzura, skóra, bluzka, spodnie, buty, wzory, tatuaże, dodatki. Odczytaj punkty w pikselach od lewego górnego rogu. Sprawdź prawdziwy rozmiar pliku, bo podgląd może być zmniejszony.
3. **Opis** w `Projekty/<nazwa>/postac.json`, wzór w `szablony/postac_przyklad.json`.
4. **Uruchom** w folderze paczki (ścieżkę do `blender.exe` pokaże `narzedzia/pobierz.ps1 -Co blender`, a gdy Blendera nie ma, sam go pobierze):
   `blender.exe -b --factory-startup -P postacie/ze_screena.py -- Projekty/<nazwa>/postac.json`
   Ponowne uruchomienie po poprawkach: dopisz `--nadpisz`.
5. **Porównaj** w `<nazwa>_podglad.png`: po lewej screen, dalej przód, skos, bok i tył. Popraw, co się nie zgadza, i dopiero wtedy pokaż twórcy.
6. Powiedz szczerze, czego nie dało się przenieść.

## Pola
| Pole | Co wpisać |
|---|---|
| `nazwa` | małe litery bez spacji, np. `ja` |
| `screen` | plik obok `postac.json` |
| `fryzura` | franek (krótkie kolczaste), olek (gęste kręcone), kacper (czapka zimowa z pomponem), marek (krótkie gładkie i wąsy), ola (proste do ramion), zuzia (długie, najdłuższe), babcia (kok), `brak` (łysa głowa, hełm). Nie masz pewności? Zrób podgląd dwóch i porównaj. |
| `wlosy`, `skora`, `koszulka`, `rekawy`, `spodnie`, `buty`, `podeszwa`, `czapka`, `czapka_pasek` | `"#RRGGBB"` albo `[x, y]`, czyli punkt na screenie, z którego wziąć kolor. Włosy lepiej podać jako `#RRGGBB`. |
| `dlugie_rekawy` | `true`, gdy bluzka zakrywa całe ręce |
| `pasek`, `kolnierz` | kolor; bez tego pola ich nie ma |
| `wzory` | wycinki ze screena na przód: `koszulka`, `reka_lewa`, `reka_prawa`, `noga_lewa`, `noga_prawa`. Lewa i prawa tak, jak widać na screenie. |
| `dookola` | lista części, na których wzór ma być też z boku i z tyłu, np. tatuaże na rękach |
| `margines` | ile uciąć z brzegów wycinka, zwykle 0.025; zwiększ, gdy na krawędzi widać tło |
| `dodatki` | lista, opis niżej |

**Wzory:** podaj 4 rogi części w kolejności: lewy górny, prawy górny, prawy dolny, lewy dolny, np. `"koszulka": [[174,211],[279,210],[280,331],[173,331]]`. Skrypt sam wyprostuje pochyloną rękę czy nogę. Ręka to cała długość od ramienia do dłoni, noga od pasa do buta. Gdy ubranie jest gładkie, wystarczy kolor.

## Dodatki
Gotowe: `okulary`, `czapka_z_daszkiem`, `sluchawki`, `korona`, `rogi`, `kocie_uszy`, `plecak`, `peleryna`, `krawat`, `lancuch`, `maska`. Każdy ma `kolor`, a część też `kolor2` (daszek, nauszniki, środek uszu, szelki). Metal: `"metal": 1, "chropowatosc": 0.3`.

Czegoś brakuje? Ułóż to z brył `klocek`, `kula`, `walec`, `stozek`:
`{"typ": "klocek", "kosc": "przedramie.L", "x": 0.4, "y": -0.3, "z": 0.72, "szer": 0.06, "gleb": 0.7, "wys": 0.06, "kolor": "#CBD5E1"}`
- Postać ma 1,74 wysokości i stoi w punkcie 0. Przód to ujemne `y`. Głowa: `z` od 1,25 do 1,74, przód twarzy `y` = -0,23. Tułów: `z` od 0,65 do 1,25. Dłonie: `x` = 0,4 i -0,4, `z` = 0,7.
- `kosc` mówi, z czym się rusza: `glowa`, `tulow`, `przedramie.L`, `przedramie.R`, `udo.L`, `lydka.L` itd.
- `obrot` w stopniach wokół osi `os` (`x`, `y`, `z`).

## Czego nie da się przenieść
- Twarz jest z paczki, bo musi mówić i zmieniać miny.
- Fryzura jest najbliższa z gotowych, nie identyczna.
- Tyłu nie widać na screenie, więc ma sam kolor.
- Skin z gry, która nie jest klockowa, wyjdzie jako klockowa wersja.

Gdy screen pokazuje prawdziwego człowieka, zrób tylko luźną klockową postać w podobnym ubraniu i bez wyśmiewania. Własny skin zostaje u twórcy na komputerze, nie wrzucaj go nigdzie.
