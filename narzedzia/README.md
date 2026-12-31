# Narzędzia

| Plik | Co robi |
|---|---|
| `sprawdz_komputer.ps1` | pokazuje, co jest zainstalowane, a czego brakuje |
| `pobierz.ps1` | sam pobiera Blendera i ffmpeg do tego folderu, gdy ich brakuje |
| `sprawdz_film.ps1` | rozmiar, długość, głośność, cisza, czarne miejsca i arkusz klatek |
| `napisy.ps1` | nakłada napisy z pliku tekstowego i znak wodny |
| `zamaz.ps1` | zamazuje prywatne miejsca w podanym czasie |
| `historyjka.ps1` | robi historyjkę 3D z pliku `ujecia.json` (używa `historyjka.py` i Blendera) |
| `glos_probny.ps1` | darmowy głos z Windows, żeby ustawić tempo przed nagraniem |
| `zmniejsz_do_10MB.ps1` | mniejsza kopia krótkiego filmu |
| `uruchom_w_ae.ps1`, `renderuj_ae.ps1` | tylko dla osób z After Effects |
| `znajdz.ps1` | szuka programów, używany przez pozostałe skrypty |

Przykłady:

```powershell
powershell -ExecutionPolicy Bypass -File narzedzia\sprawdz_film.ps1 -Film "Projekty\film\podglad.mp4"
```

```powershell
powershell -ExecutionPolicy Bypass -File narzedzia\napisy.ps1 -Film "Projekty\film\film.mp4" -Slowa "Projekty\film\slowa.txt" -Wynik "Projekty\film\film_napisy.mp4" -Znak "@TwojKanal"
```

```powershell
powershell -ExecutionPolicy Bypass -File narzedzia\zamaz.ps1 -Film "Projekty\film\klip.mp4" -Wynik "Projekty\film\klip_zamazany.mp4" -Obszary "1500,20,380,60,0,12.5"
```

```powershell
powershell -ExecutionPolicy Bypass -File narzedzia\historyjka.ps1 -Ujecia "szablony\historyjka_przyklad.json" -Folder "Projekty\przyklad\proba1" -Proba
```

Obszary do zamazania: `x,y,szerokość,wysokość,od,do` w pikselach i sekundach, kilka oddziel średnikiem. Skrypty nie nadpisują oryginałów.
