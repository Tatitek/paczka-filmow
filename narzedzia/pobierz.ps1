# Pobiera Blendera i ffmpeg do folderu narzedzia, gdy ich nie ma. Bez instalatora i bez okna administratora.
# powershell -ExecutionPolicy Bypass -File narzedzia\pobierz.ps1                (oba programy)
# powershell -ExecutionPolicy Bypass -File narzedzia\pobierz.ps1 -Co blender    (tylko jeden: blender albo ffmpeg)
#   Zrodla: download.blender.org oraz GitHub GyanD (wydania ffmpeg dla Windows, wskazane na ffmpeg.org). Kazdy plik jest sprawdzany suma SHA256.
#   Przerwane pobieranie ruszy od miejsca, w ktorym stanelo. Zeby usunac program, skasuj narzedzia\blender albo narzedzia\ffmpeg.
#   -Wymus      pobierz, nawet gdy program jest juz zainstalowany w Windows
param([ValidateSet('wszystko', 'blender', 'ffmpeg')][string]$Co = 'wszystko', [switch]$Wymus)
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'; [Net.ServicePointManager]::SecurityProtocol = 'Tls12'
. (Join-Path $PSScriptRoot "znajdz.ps1")
function Save-Program([string]$Nazwa, [string]$Adres, [string]$Suma, [int]$MB, [int]$WolneGB, [string]$Szukany) {
    $cel = Join-Path $PSScriptRoot $Nazwa; $tmp = Join-Path $PSScriptRoot "_pobieranie_$Nazwa"
    if ((Get-PSDrive (Resolve-Path $PSScriptRoot).Drive.Name).Free -lt $WolneGB * 1GB) { throw "Za malo miejsca na dysku. $Nazwa potrzebuje $WolneGB GB." }
    $plik = $Adres.Split('/')[-1]; New-Item -ItemType Directory -Force $tmp | Out-Null; Push-Location -LiteralPath $tmp
    try {
        "Pobieram $Nazwa, ok. $MB MB, z $(([uri]$Adres).Host)"
        if (-not ((Test-Path $plik) -and (Get-FileHash $plik -Algorithm SHA256).Hash -eq $Suma)) {
            & "$env:SystemRoot\System32\curl.exe" -L --fail --silent --show-error --retry 5 --retry-delay 3 --connect-timeout 30 --speed-limit 1000 --speed-time 60 -C - -o $plik $Adres
            if ($LASTEXITCODE -in 22, 33, 36 -and (Test-Path $plik)) { Remove-Item $plik -Force; throw "Stary kawalek pliku nie pasowal, usunalem go. Uruchom jeszcze raz." }
            if ($LASTEXITCODE -ne 0) { throw "Pobieranie przerwane. Sprawdz internet i uruchom jeszcze raz." }
            if ((Get-FileHash $plik -Algorithm SHA256).Hash -ne $Suma) { Remove-Item $plik -Force; throw "Plik $plik jest uszkodzony, usunalem go. Uruchom jeszcze raz." }
        }
        "Suma SHA256 zgodna, rozpakowuje"
        if (Test-Path r) { Remove-Item r -Recurse -Force }; New-Item -ItemType Directory r | Out-Null
        & "$env:SystemRoot\System32\tar.exe" -xf $plik -C r
        if ($LASTEXITCODE -ne 0) { throw "Rozpakowanie sie nie udalo." }
        $exe = Get-ChildItem r -Recurse -Filter $Szukany | Select-Object -First 1; if (-not $exe) { throw "W pliku nie ma $Szukany." }
        if (Test-Path -LiteralPath $cel) { throw "Folder $cel juz istnieje, ale program w nim nie dziala. Zmien mu nazwe i uruchom jeszcze raz." }
        Move-Item -LiteralPath $exe.Directory.FullName -Destination $cel
    } finally { Pop-Location }
    Remove-Item -LiteralPath $tmp -Recurse -Force
    "GOTOWE $Nazwa`: $(Join-Path $cel $Szukany)"
}
try {
    if ($Co -ne 'blender') {
        $p = Find-Program ffmpeg -Cicho; $q = Find-Program ffprobe -Cicho; $wlasny = $p -and $p.StartsWith($PSScriptRoot)
        if ($p -and $q -and ($wlasny -or -not $Wymus)) { "JEST ffmpeg: $p" }
        else { Save-Program ffmpeg 'https://github.com/GyanD/codexffmpeg/releases/download/9.1/ffmpeg-9.1-essentials_build.zip' 'b9bbbb3acece000cbeec994f856649354e52c773807841e78908374b24d658fd' 115 1 'ffmpeg.exe' }
    }
    if ($Co -ne 'ffmpeg') {
        $p = Find-Program Blender -Cicho; $wlasny = $p -and $p.StartsWith($PSScriptRoot); $stary = $false
        if ($p -and -not $wlasny -and (Split-Path (Split-Path $p) -Leaf) -match '(\d+\.\d+)') { $stary = [version]$matches[1] -lt [version]'5.3' }
        if ($p -and ($wlasny -or -not ($Wymus -or $stary))) { "JEST Blender: $p" }
        else {
            if ($stary) { "Zainstalowany Blender jest za stary dla tej paczki, zostawiam go i pobieram nowszego obok" }
            Save-Program blender 'https://download.blender.org/release/Blender5.3/blender-5.3.1-windows-x64.zip' '7545c1e6e505297e8ba63d2cd6939daeba6c90c91946a8f6b7ef741e334b8005' 425 3 'blender.exe'
        }
    }
} catch { "BLAD: $($_.Exception.Message)"; exit 1 }
