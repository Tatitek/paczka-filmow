# Zamazuje wybrane prostokaty na filmie, np. e-mail albo nazwe konta. Oryginal zostaje bez zmian.
# powershell -ExecutionPolicy Bypass -File zamaz.ps1 -Film film.mp4 -Wynik film_zamazany.mp4 -Obszary "x,y,szer,wys,od,do; x,y,szer,wys,od,do"
# Przyklad: -Obszary "1500,20,380,60,0,12.5; 40,900,300,80,30,41"   (piksele i sekundy)
param([Parameter(Mandatory)][string]$Film, [Parameter(Mandatory)][string]$Wynik, [Parameter(Mandatory)][string]$Obszary, [switch]$Nadpisz)
. (Join-Path $PSScriptRoot "znajdz.ps1"); $ff = Find-Program ffmpeg; $fp = Find-Program ffprobe; $inv = [Globalization.CultureInfo]::InvariantCulture
$Film = (Resolve-Path -LiteralPath $Film).ProviderPath; $Wynik = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Wynik)
if ($Wynik -eq $Film) { "Wynik musi miec inna nazwe niz oryginal."; exit 1 }
if ((Test-Path -LiteralPath $Wynik) -and -not $Nadpisz) { "Plik juz istnieje: $Wynik (dodaj -Nadpisz albo podaj inna nazwe)"; exit 1 }
$W, $H = (& $fp -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 $Film).Trim(',').Split(',') | ForEach-Object { [int]$_ }
$f = @(); $we = '[0:v]'; $i = 0
foreach ($o in ($Obszary.Split(';') | Where-Object { $_.Trim() })) {
    $n = @($o.Split(',') | ForEach-Object { [double]::Parse($_.Trim(), $inv) })
    if ($n.Count -ne 6 -or $n[5] -le $n[4]) { "Zly obszar: $o  (ma byc: x,y,szer,wys,od,do)"; exit 1 }
    $x = [int]$n[0]; $y = [int]$n[1]; $s = [int]$n[2]; $z = [int]$n[3]
    if ($x -lt 0 -or $y -lt 0 -or $s -lt 8 -or $z -lt 8 -or $x + $s -gt $W -or $y + $z -gt $H) { "Obszar wychodzi poza obraz ${W}x${H} albo jest za maly: $o"; exit 1 }
    # male kwadraciki + rozmycie: tekstu nie da sie odczytac
    $f += "${we}split[a$i][b$i];[b$i]crop=${s}:${z}:${x}:${y},scale=$([math]::Max(2, [int]($s / 40))):$([math]::Max(1, [int]($z / 40))):flags=area,scale=${s}:${z}:flags=bilinear[c$i];[a$i][c$i]overlay=${x}:${y}:enable='between(t,$($n[4].ToString($inv)),$($n[5].ToString($inv)))'[v$i]"
    $we = "[v$i]"; $i++
}
& $ff -v error -y -i $Film -filter_complex ($f -join ';') -map $we -map 0:a? -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a copy -movflags +faststart $Wynik
if ($LASTEXITCODE -ne 0) { "BLAD ffmpeg"; exit 1 }
"GOTOWE $Wynik, zamazanych miejsc $i. Obejrzyj klatki z poczatku, srodka i konca kazdego miejsca."
