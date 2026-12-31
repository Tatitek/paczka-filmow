# Uruchamia skrypt .jsx w OSOBNEJ kopii After Effects BEZ OKNA (ok. 10 s). Otwarte okno uzytkownika zostaje nietkniete.
# powershell -ExecutionPolicy Bypass -File uruchom_w_ae.ps1 -Skrypt "C:\...\film.jsx"
# Skrypt powinien na koncu wywolac raport("OK ...") albo raport("BLAD ...") z ae_biblioteka.jsx.
param([Parameter(Mandatory)][string]$Skrypt, [int]$Limit = 90)
. (Join-Path $PSScriptRoot "znajdz.ps1"); $ae = Find-Program AfterFX
$plik = (Resolve-Path -LiteralPath $Skrypt).ProviderPath
$pub = "C:\Users\Public\claude_ae"
if (Test-Path $pub) { "Folder $pub juz istnieje. Inne zadanie moze jeszcze trwac."; exit 1 }
New-Item -ItemType Directory $pub | Out-Null
$kod = 1
try {
    # sciezka zakodowana jak adres, wiec polskie litery nie przeszkadzaja
    $uri = "/c/" + (($plik.Substring(3) -split '\\' | ForEach-Object { [Uri]::EscapeDataString($_) }) -join '/')
    "`$.evalFile(new File('$uri'));" | Set-Content "$pub\start.jsx" -Encoding ASCII
    $p = Start-Process $ae -ArgumentList '-noui', '-m', '-r', "$pub\start.jsx" -PassThru
    $t = [Diagnostics.Stopwatch]::StartNew()
    while ($t.Elapsed.TotalSeconds -lt $Limit -and -not (Test-Path "$pub\log.txt") -and -not $p.HasExited) { Start-Sleep -Milliseconds 500 }
    Start-Sleep 1
    if (Test-Path "$pub\log.txt") { $w = Get-Content "$pub\log.txt" -Raw -Encoding UTF8; $w; if ($w -like 'OK*') { $kod = 0 } } else { "Brak odpowiedzi skryptu po $([int]$t.Elapsed.TotalSeconds) s" }
    if (-not $p.WaitForExit(30000)) { "After Effects (proces $($p.Id)) sie nie zamknal, zamykam te kopie."; Stop-Process -Id $p.Id -Force }
} finally { Remove-Item $pub -Recurse -Force -ErrorAction SilentlyContinue }
exit $kod
