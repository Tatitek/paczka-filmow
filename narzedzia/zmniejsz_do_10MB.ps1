# Robi mniejsza kopie filmu (domyslnie do 9,3 MB) i mierzy zgodnosc z oryginalem. Oryginal zostaje bez zmian.
# Dobre dla shortsow. Przy filmach powyzej ok. 1 minuty jakosc wyraznie spadnie.
# powershell -ExecutionPolicy Bypass -File zmniejsz_do_10MB.ps1 -Film "C:\...\short.mp4"
param([Parameter(Mandatory)][string]$Film, [double]$MB = 9.3)
. (Join-Path $PSScriptRoot "znajdz.ps1"); $ff = Find-Program ffmpeg; $fp = Find-Program ffprobe
$Film = (Resolve-Path -LiteralPath $Film).ProviderPath
if ((Get-Item -LiteralPath $Film).Length -le $MB * 1MB) { "Film juz sie miesci, kopia niepotrzebna."; exit 0 }
$wy = [IO.Path]::ChangeExtension($Film, $null).TrimEnd('.') + "_maly.mp4"
$dl = [double]::Parse((& $fp -v error -show_entries format=duration -of csv=p=0 $Film), [Globalization.CultureInfo]::InvariantCulture)
$k = [int]($MB * 8 * 1024 * 1.024 / $dl * 0.98 - 192)
if ($k -lt 500) { "Film jest za dlugi ($([int]$dl) s), zeby zmiescic go w $MB MB w dobrej jakosci."; exit 1 }
$tmp = Join-Path $env:TEMP "maly_$PID"; New-Item -ItemType Directory $tmp | Out-Null; $log = "$tmp\ssim.txt"
Push-Location $tmp
try {
    & $ff -v error -y -i $Film -an -c:v libx264 -preset medium -b:v "${k}k" -pass 1 -f null NUL
    & $ff -v error -y -i $Film -c:v libx264 -preset slow -b:v "${k}k" -pass 2 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart $wy
    $ErrorActionPreference = 'Continue'
    & $ff -hide_banner -nostats -i $wy -i $Film -lavfi "[0:v][1:v]ssim" -an -f null - 2> $log
    $s = [regex]::Match((Get-Content $log -Raw), 'All:([\d.]+)').Groups[1].Value
    "GOTOWE $wy ($([math]::Round((Get-Item -LiteralPath $wy).Length/1MB,2)) MB, zgodnosc z oryginalem $s; 0.98 i wiecej jest dobrze)"
} finally { Pop-Location; Remove-Item $tmp -Recurse -Force }
