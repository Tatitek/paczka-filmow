# Renderuje kompozycje z zapisanego projektu do MP4 (aerender). Uruchamiaj dopiero po zgodzie uzytkownika.
# powershell -ExecutionPolicy Bypass -File renderuj_ae.ps1 -Projekt "C:\...\film.aep" -Kompozycja "FILM" -Wynik "C:\...\film.mp4"
param([Parameter(Mandatory)][string]$Projekt, [Parameter(Mandatory)][string]$Kompozycja, [Parameter(Mandatory)][string]$Wynik,
      [string]$Szablon = "H.264 - Match Render Settings - 40 Mbps", [switch]$Nadpisz)
. (Join-Path $PSScriptRoot "znajdz.ps1"); $ar = Find-Program aerender
if ((Test-Path -LiteralPath $Wynik) -and -not $Nadpisz) { "Plik juz istnieje: $Wynik (podaj inna nazwe albo dodaj -Nadpisz)"; exit 1 }
$pub = "C:\Users\Public\claude_render_$PID"
New-Item -ItemType Directory $pub | Out-Null
$kod = 1
try {
    Copy-Item -LiteralPath $Projekt "$pub\projekt.aep"
    $t = [Diagnostics.Stopwatch]::StartNew()
    & $ar -project "$pub\projekt.aep" -comp $Kompozycja -OMtemplate $Szablon -output "$pub\wynik.mp4" | Tee-Object "$pub\log.txt" | Select-String "Finished|ERROR|WARNING|error" | ForEach-Object { "$_" }
    if ((Test-Path "$pub\wynik.mp4") -and (Get-Item "$pub\wynik.mp4").Length -gt 0) {
        Move-Item "$pub\wynik.mp4" $Wynik -Force
        "GOTOWE $Wynik ($([math]::Round((Get-Item -LiteralPath $Wynik).Length/1MB,1)) MB, $([int]$t.Elapsed.TotalSeconds) s)"; $kod = 0
    } else { "BLAD, koniec dziennika:"; Get-Content "$pub\log.txt" -Tail 12 }
} finally { Remove-Item $pub -Recurse -Force -ErrorAction SilentlyContinue }
exit $kod
