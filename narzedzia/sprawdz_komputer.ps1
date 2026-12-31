# Pokazuje, co jest zainstalowane. Niczego nie instaluje.
# powershell -ExecutionPolicy Bypass -File narzedzia\sprawdz_komputer.ps1
. (Join-Path $PSScriptRoot "znajdz.ps1")
function Show-Line($co, $sciezka, $gdyBrak) { if ($sciezka) { "[JEST]  $co  ($sciezka)" } else { "[BRAK]  $co  - $gdyBrak" } }
"--- POTRZEBNE"
Show-Line "ffmpeg" (Find-Program ffmpeg -Cicho) "uruchom narzedzia\pobierz.ps1 -Co ffmpeg"
Show-Line "ffprobe" (Find-Program ffprobe -Cicho) "pobiera sie razem z ffmpeg"
"--- DODATKOWE (bez nich tez zrobisz film)"
Show-Line "Blender (tylko do historyjek 3D)" (Find-Program Blender -Cicho) "uruchom narzedzia\pobierz.ps1 -Co blender"
Show-Line "CapCut" (Find-Program CapCut -Cicho) "niepotrzebny, film zlozy ffmpeg"
Show-Line "DaVinci Resolve" (Find-Program Resolve -Cicho) "niepotrzebny, film zlozy ffmpeg"
Show-Line "After Effects" (Find-Program AfterFX -Cicho) "animacje zrobi ffmpeg"
Show-Line "Premiere Pro" (Find-Program Premiere -Cicho) "film zlozy ffmpeg"
try {
    Add-Type -AssemblyName System.Runtime.WindowsRuntime
    [void][Windows.Media.SpeechSynthesis.SpeechSynthesizer, Windows.Media, ContentType = WindowsRuntime]
    $g = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices | Where-Object { $_.Language -like 'pl*' } | ForEach-Object DisplayName
} catch { $g = $null }
Show-Line "polski glos Windows (glos probny)" ($g -join ', ') "dodaj w Ustawieniach: Czas i jezyk, Mowa"
$d = Get-PSDrive ((Resolve-Path $PSScriptRoot).Drive.Name)
"--- wolne miejsce: $([math]::Round($d.Free / 1GB)) GB"
