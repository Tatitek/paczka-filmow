# Sprawdza gotowy film: rozmiar, dlugosc, glosnosc, cisze, czarne miejsca i robi arkusz klatek <film>_klatki.jpg
# powershell -ExecutionPolicy Bypass -File sprawdz_film.ps1 -Film "C:\...\film.mp4" [-Klatek 24]
param([Parameter(Mandatory)][string]$Film, [int]$Klatek = 24, [string]$Arkusz)
. (Join-Path $PSScriptRoot "znajdz.ps1"); $ff = Find-Program ffmpeg; $fp = Find-Program ffprobe
$Film = (Resolve-Path -LiteralPath $Film).ProviderPath
if (-not $Arkusz) { $Arkusz = [IO.Path]::ChangeExtension($Film, $null).TrimEnd('.') + "_klatki.jpg" }
$j = (& $fp -v error -print_format json -show_streams -show_format $Film) -join "`n" | ConvertFrom-Json
$v = $j.streams | Where-Object codec_type -eq 'video' | Select-Object -First 1
$a = $j.streams | Where-Object codec_type -eq 'audio' | Select-Object -First 1
$inv = [Globalization.CultureInfo]::InvariantCulture
$dl = [double]::Parse($j.format.duration, $inv)
"Obraz:   $($v.width)x$($v.height), $($v.r_frame_rate) kl./s, $($v.codec_name), klatek $($v.nb_frames)"
"Dlugosc: $([math]::Round($dl,2)) s, $([math]::Round($j.format.size/1MB,1)) MB"
$ErrorActionPreference = 'Continue'
$log = Join-Path $env:TEMP "sprawdz_$PID.txt"
if ($a) {
    & $ff -hide_banner -nostats -i $Film -vn -af "ebur128=peak=true:framelog=quiet,silencedetect=n=-50dB:d=1" -f null - 2> $log
    $t = Get-Content $log -Raw
    "Dzwiek:  $($a.codec_name), glosnosc $([regex]::Match($t,'I:\s+(-?[\d.]+|-inf) LUFS').Groups[1].Value) LUFS, szczyt $([regex]::Match($t,'Peak:\s+(-?[\d.]+|-inf) dBFS').Groups[1].Value) dB"
    [regex]::Matches($t, 'silence_start: ([\d.]+)') | ForEach-Object { "  cisza od $($_.Groups[1].Value) s" }
} else { "Dzwiek:  BRAK" }
& $ff -hide_banner -nostats -i $Film -an -vf "scale=320:-2,blackdetect=d=0.4:pix_th=0.08" -f null - 2> $log
[regex]::Matches((Get-Content $log -Raw), 'black_start:([\d.]+) black_end:([\d.]+)') | ForEach-Object { "  czarny obraz $($_.Groups[1].Value)-$($_.Groups[2].Value) s" }
Remove-Item $log -ErrorAction SilentlyContinue
$kol = if ($v.height -gt $v.width) { 8 } else { 6 }
$wiersze = [math]::Ceiling($Klatek / $kol); $n = $kol * $wiersze
$fps = ($n / $dl).ToString("0.######", $inv)
$sz = if ($kol -eq 8) { 220 } else { 320 }
& $ff -v error -y -i $Film -vf "fps=$fps,scale=${sz}:-2,tile=${kol}x${wiersze}:padding=4" -frames:v 1 -q:v 3 $Arkusz
"Arkusz:  $Arkusz (klatka co $([math]::Round($dl/$n,2)) s)"
