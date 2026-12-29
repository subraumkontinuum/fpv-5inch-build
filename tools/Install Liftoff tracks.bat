<# :
@echo off
rem Double-click: copies the AI tracks (ai-straight, ai-slalom, ai-oval) into Liftoff. Only adds its own three folders, no admin rights needed.
set "SELF=%~f0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-Expression (Get-Content -LiteralPath $env:SELF -Raw)"
pause
exit /b
#>
$here = Split-Path -Parent $env:SELF
$from = @((Join-Path $here 'Tracks'), (Join-Path $here '..\config\liftoff\Tracks')) | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
$game = Join-Path $env:USERPROFILE 'AppData\LocalLow\LuGus Studios\Liftoff'
if (-not $from) {
    Write-Host 'The folder "Tracks" is missing: unzip everything first and keep it next to this file.' -ForegroundColor Red
} elseif (-not (Test-Path -LiteralPath $game)) {
    Write-Host "Liftoff's folder is missing: $game" -ForegroundColor Red
    Write-Host 'Start Liftoff once, close it, then run this again.'
} else {
    $to = Join-Path $game 'Tracks'
    New-Item -ItemType Directory -Force -Path $to | Out-Null
    foreach ($d in (Get-ChildItem -LiteralPath $from -Directory)) {
        $f = Get-ChildItem -LiteralPath $d.FullName -Filter '*.track' | Select-Object -First 1
        $name = [regex]::Match((Get-Content -LiteralPath $f.FullName -Raw), '<name>(ai-[^<]+)</name>').Groups[1].Value
        Copy-Item -LiteralPath $d.FullName -Destination $to -Recurse -Force
        Write-Host "  OK  $name" -ForegroundColor Green
    }
    Write-Host "`nCopied to $to"
    Write-Host 'Restart Liftoff, then: Single Player, Free Flight, The Drawing Board, ai-straight.'
}
