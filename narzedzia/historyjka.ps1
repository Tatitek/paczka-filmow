# Robi historyjke 3D z pliku .json: klatki w Blenderze, dzwiek, napisy i gotowy film.
# powershell -ExecutionPolicy Bypass -File historyjka.ps1 -Ujecia "Projekty\nazwa\ujecia.json" -Folder "Projekty\nazwa\podglad" [-Wysokosc 960] [-Znak "@TwojKanal"] [-Proba]
#   -Proba      tylko jeden obrazek z kilku miejsc na sekunde i arkusz do obejrzenia (szybko)
#   Pelna jakosc: -Wysokosc 1920 w nowym folderze. Przerwany render ruszy od miejsca, w ktorym stanal.
#   Po zmianie ujec uzyj nowego folderu, bo gotowe klatki nie sa liczone od nowa.
param([Parameter(Mandatory)][string]$Ujecia, [Parameter(Mandatory)][string]$Folder, [int]$Wysokosc = 960, [string]$Znak = "", [int]$Procesy = 3, [switch]$Proba)
. (Join-Path $PSScriptRoot "znajdz.ps1"); $ff = Find-Program ffmpeg; $bl = Find-Program Blender
$Ujecia = (Resolve-Path -LiteralPath $Ujecia).ProviderPath; New-Item -ItemType Directory -Force $Folder | Out-Null; $Folder = (Resolve-Path -LiteralPath $Folder).ProviderPath
$skrypt = Join-Path $PSScriptRoot "historyjka.py"; $krok = 1; if ($Proba) { $krok = 20; $Wysokosc = 480 }
$t = [Diagnostics.Stopwatch]::StartNew()
$j = foreach ($i in 0..($Procesy - 1)) {
    Start-Job { param($bl, $s, $u, $f, $w, $k, $c) & $bl -b --factory-startup -P $s -- $u $f $w $k $c 2>&1 | ForEach-Object { "$_" } | Select-String "HISTORYJKA|KLATKI OK|BLAD|Error|line \d+, in" | ForEach-Object { "$_" } } -ArgumentList $bl, $skrypt, $Ujecia, $Folder, $Wysokosc, $krok, "$i/$Procesy"
}
$log = @(Receive-Job $j -Wait -AutoRemoveJob); $log | Select-Object -Unique
if (@($log -like 'KLATKI OK*').Count -ne $Procesy) { "BLAD: render sie nie skonczyl. Popraw blad powyzej i uruchom jeszcze raz."; exit 1 }
$n = @(Get-ChildItem "$Folder\klatki\f_*.jpg").Count
if ($Proba) {
    $l = Get-ChildItem "$Folder\klatki\f_*.jpg" | Sort-Object Name | ForEach-Object { "file 'klatki/$($_.Name)'" }; [IO.File]::WriteAllLines("$Folder\lista.txt", $l)
    & $ff -v error -y -f concat -safe 0 -i "$Folder\lista.txt" -vf "scale=180:-2,tile=10x$([math]::Ceiling($n / 10)):padding=3" -frames:v 1 "$Folder\arkusz.jpg"
    "PROBA GOTOWA: $Folder\arkusz.jpg, obrazkow $n, $([int]$t.Elapsed.TotalSeconds) s"; exit 0
}
& $ff -v error -y -framerate 30 -i "$Folder\klatki\f_%05d.jpg" -i "$Folder\dzwiek.wav" -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$Folder\bez_napisow.mp4"
if ($LASTEXITCODE -ne 0) { "BLAD ffmpeg"; exit 1 }
& (Join-Path $PSScriptRoot "napisy.ps1") -Film "$Folder\bez_napisow.mp4" -Slowa "$Folder\slowa.txt" -Wynik "$Folder\film.mp4" -Znak $Znak -Wysokosc 78 -Nadpisz
"KLATEK $n, czas pracy $([int]$t.Elapsed.TotalSeconds) s"
