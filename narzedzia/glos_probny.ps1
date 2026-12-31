# Probny lektor z Windowsa (darmowy, bez internetu) z czasami slow. Sluzy tylko do ustawienia tempa.
# glos_probny.ps1 -Tekst tekst.txt -Folder glos   (jedna linijka = jedno zdanie, *gwiazdki* = czerwone slowo)
param([string]$Tekst, [string]$Folder, [double]$Tempo = 1.25, [string]$Glos = "Adam", [double]$Ton = 1.0)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[void][Windows.Media.SpeechSynthesis.SpeechSynthesizer, Windows.Media, ContentType = WindowsRuntime]
[void][Windows.Storage.Streams.DataReader, Windows.Storage.Streams, ContentType = WindowsRuntime]
$as = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Wait-Op($op, $typ) { $t = $as.MakeGenericMethod($typ).Invoke($null, @($op)); $t.Wait(); $t.Result }
New-Item -ItemType Directory -Force $Folder | Out-Null
$syn = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer
$syn.Voice = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices | Where-Object { $_.DisplayName -like "*$Glos*" } | Select-Object -First 1
if (-not $syn.Voice) { $syn.Voice = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices | Where-Object { $_.Language -like "pl*" } | Select-Object -First 1 }; if (-not $syn.Voice) { "Brak polskiego glosu w Windows. Dodaj go w Ustawieniach (Czas i jezyk, Mowa)."; exit 1 }
$syn.Options.SpeakingRate = $Tempo; $syn.Options.AudioPitch = $Ton; $syn.Options.IncludeWordBoundaryMetadata = $true
$i = 0
$wynik = foreach ($l in ([IO.File]::ReadAllLines($Tekst) | Where-Object { $_.Trim() })) {
    $i++; $l = $l -replace '^\d+\|', ''; $czysty = $l.Replace('*', '')
    $st = Wait-Op ($syn.SynthesizeTextToStreamAsync($czysty)) ([Windows.Media.SpeechSynthesis.SpeechSynthesisStream])
    $rd = New-Object Windows.Storage.Streams.DataReader($st.GetInputStreamAt(0)); [void](Wait-Op ($rd.LoadAsync([uint32]$st.Size)) ([uint32]))
    $b = New-Object byte[] ([int]$st.Size); $rd.ReadBytes($b); [IO.File]::WriteAllBytes((Join-Path $Folder ("{0:00}.wav" -f $i)), $b)
    [pscustomobject]@{ nr = $i; tekst = $l; czasy = @($st.Markers | ForEach-Object { [math]::Round($_.Time.TotalSeconds, 3) }) }
}
[IO.File]::WriteAllText((Join-Path $Folder "czasy.json"), (ConvertTo-Json @($wynik) -Depth 5))
"zdan $i, glos $($syn.Voice.DisplayName)"
