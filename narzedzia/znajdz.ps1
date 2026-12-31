# Szuka programu na tym komputerze: ffmpeg, ffprobe, AfterFX, aerender, Premiere, Blender, Resolve, CapCut. Uzywane przez pozostale skrypty.
function Find-Program([string]$Nazwa, [switch]$Cicho) {
    $m = @()
    if ($Nazwa -in 'ffmpeg', 'ffprobe') {
        $m += Join-Path $PSScriptRoot "ffmpeg\$Nazwa.exe"
        $c = Get-Command $Nazwa -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($c) { $m += $c.Source }
        $m += "$env:LOCALAPPDATA\Microsoft\WinGet\Links\$Nazwa.exe"
        $m += Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\Gyan.FFmpeg*" -Recurse -Filter "$Nazwa.exe" -ErrorAction SilentlyContinue | ForEach-Object FullName
    } elseif ($Nazwa -in 'AfterFX', 'aerender') {
        $m += Get-ChildItem "$env:ProgramFiles\Adobe" -Directory -Filter "Adobe After Effects 20*" -ErrorAction SilentlyContinue | Sort-Object Name -Descending | ForEach-Object { Join-Path $_.FullName "Support Files\$Nazwa.exe" }
    } elseif ($Nazwa -eq 'Blender') {
        $m += Join-Path $PSScriptRoot "blender\blender.exe"
        $m += Get-ChildItem "$env:ProgramFiles\Blender Foundation" -Directory -Filter "Blender *" -ErrorAction SilentlyContinue | Sort-Object { [version]($_.Name -replace '[^\d.]', '') } -Descending | ForEach-Object { Join-Path $_.FullName "blender.exe" }
    } elseif ($Nazwa -eq 'Resolve') {
        $m += "$env:ProgramFiles\Blackmagic Design\DaVinci Resolve\Resolve.exe"
    } elseif ($Nazwa -eq 'CapCut') {
        $m += "$env:LOCALAPPDATA\CapCut\Apps\CapCut.exe"
    } elseif ($Nazwa -eq 'Premiere') {
        $m += Get-ChildItem "$env:ProgramFiles\Adobe" -Directory -Filter "Adobe Premiere Pro 20*" -ErrorAction SilentlyContinue | Sort-Object Name -Descending | ForEach-Object { Join-Path $_.FullName "Adobe Premiere Pro.exe" }
    }
    foreach ($p in $m) { if ($p -and (Test-Path -LiteralPath $p)) { return $p } }
    if (-not $Cicho) { throw "Nie ma programu $Nazwa. Uruchom narzedzia\sprawdz_komputer.ps1, zeby zobaczyc, czego brakuje." }
}
