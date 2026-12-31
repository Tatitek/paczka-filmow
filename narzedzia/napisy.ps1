# Naklada na film napisy i znak wodny (bez After Effects). Oryginal zostaje bez zmian.
# powershell -ExecutionPolicy Bypass -File napisy.ps1 -Film film.mp4 -Slowa slowa.txt -Wynik film_napisy.mp4 [-Znak "@TwojKanal"] [-Wysokosc 80]
# Wzor pliku z napisami: szablony\slowa.txt   (start | koniec | tekst, gwiazdka na poczatku = kolor wyrozniony)
param([Parameter(Mandatory)][string]$Film, [Parameter(Mandatory)][string]$Slowa, [Parameter(Mandatory)][string]$Wynik,
      [string]$Znak = "", [int]$Wysokosc = 80, [string]$Czcionka = "Arial Black", [switch]$Nadpisz)
. (Join-Path $PSScriptRoot "znajdz.ps1"); $ff = Find-Program ffmpeg; $fp = Find-Program ffprobe
$inv = [Globalization.CultureInfo]::InvariantCulture
$Film = (Resolve-Path -LiteralPath $Film).ProviderPath; $Slowa = (Resolve-Path -LiteralPath $Slowa).ProviderPath
$Wynik = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Wynik)
if ($Wynik -eq $Film) { "Wynik musi miec inna nazwe niz oryginal."; exit 1 }
if ((Test-Path -LiteralPath $Wynik) -and -not $Nadpisz) { "Plik juz istnieje: $Wynik (dodaj -Nadpisz albo podaj inna nazwe)"; exit 1 }
$w, $h = (& $fp -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 $Film).Trim(',').Split(',') | ForEach-Object { [int]$_ }
function Get-Czas([double]$s) { $c = [int][math]::Round([math]::Max(0, $s) * 100); "{0}:{1:00}:{2:00}.{3:00}" -f [math]::Floor($c / 360000), ([math]::Floor($c / 6000) % 60), ([math]::Floor($c / 100) % 60), ($c % 100) }
$bok = [math]::Min($w, $h); $r = [int]($bok * .085); $ob = [math]::Max(2, [int]($r * .10)); $x = [int]($w / 2); $y = [int]($h * $Wysokosc / 100)
$l = @("[Script Info]", "ScriptType: v4.00+", "PlayResX: $w", "PlayResY: $h", "ScaledBorderAndShadow: yes", "WrapStyle: 0", "[V4+ Styles]",
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
    "Style: N,$Czcionka,$r,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,$ob,2,5,40,40,0,1",
    "Style: W,$Czcionka,$([int]($bok * .037)),&HB4FFFFFF,&HB4FFFFFF,&HC8000000,&HFF000000,0,0,0,0,100,100,0,0,1,1,0,5,0,0,0,1",
    "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text")
$nr = 0; $ile = 0; $kon = -1.0
foreach ($q in [IO.File]::ReadAllLines($Slowa)) {
    $nr++; if ($q -match '^\s*(#|$)') { continue }
    $p = $q.Split('|'); $a = 0.0; $b = 0.0
    if ($p.Count -lt 3 -or -not [double]::TryParse($p[0].Trim(), 'Float', $inv, [ref]$a) -or -not [double]::TryParse($p[1].Trim(), 'Float', $inv, [ref]$b) -or $b -le $a) { "Zly zapis w wierszu ${nr}: $q"; exit 1 }
    if ($a -lt $kon - .001) { "Wiersz $nr zaczyna sie przed koncem poprzedniego."; exit 1 }
    $kon = $b; $t = $p[2].Trim(); $kol = ''; if ($t.StartsWith('*')) { $t = $t.Substring(1); $kol = '\c&H30C8FF&' }
    $t = $t.Replace('{', '(').Replace('}', ')')
    $l += "Dialogue: 1,$(Get-Czas $a),$(Get-Czas $b),N,,0,0,0,,{\pos($x,$y)\fscx80\fscy80\t(0,80,\fscx106\fscy106)\t(80,140,\fscx100\fscy100)$kol}$t"; $ile++
}
if ($Znak) { $l += "Dialogue: 0,0:00:00.00,9:00:00.00,W,,0,0,0,,{\pos($x,$([int]($h * .06)))}$Znak" }
$tmp = Join-Path $env:TEMP "napisy_$PID"; New-Item -ItemType Directory $tmp | Out-Null
Push-Location $tmp
try {
    [IO.File]::WriteAllLines("$tmp\n.ass", $l, (New-Object Text.UTF8Encoding $true))
    & $ff -v error -y -i $Film -vf "subtitles=n.ass" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a copy -movflags +faststart $Wynik
    if ($LASTEXITCODE -ne 0) { "BLAD ffmpeg"; exit 1 }
    "GOTOWE $Wynik, napisow $ile"
} finally { Pop-Location; Remove-Item $tmp -Recurse -Force }
