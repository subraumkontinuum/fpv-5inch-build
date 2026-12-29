# Analog FPV picture (Skydroid, USB camera) with as little delay as possible, through ffplay.
# Run "Low latency video.bat", or: powershell -ExecutionPolicy Bypass -File low_latency_video.ps1 [-Name "camera name"]
# 1. finds ffmpeg/ffplay; if missing, offers to install it with winget (asks first; ffmpeg is not part of this repo)
# 2. lists the cameras and lets you pick one
# 3. opens the picture without player buffer. Keys: F = full screen, Q or Esc = close
# Only one program can use the receiver at a time: close VLC, OBS and the camera in the browser first.
param([string]$Name = '')
$ErrorActionPreference = 'Continue'

function Find-Tool($n) {
    $c = Get-Command $n -ErrorAction SilentlyContinue
    if ($c) { return $c.Source }
    return $null
}

function Stop-Here($t) {
    Write-Host $t -ForegroundColor Yellow
    Read-Host 'Enter to close' | Out-Null
    exit 1
}

if (-not (Find-Tool 'ffplay') -or -not (Find-Tool 'ffmpeg')) {
    Write-Host 'ffmpeg is not installed (free, from ffmpeg.org; Windows build by gyan.dev).' -ForegroundColor Yellow
    if (-not (Find-Tool 'winget')) { Stop-Here 'Install it from https://ffmpeg.org/download.html, then start this again.' }
    if ((Read-Host 'Install it now with winget? (y/n)') -notmatch '^[yYjJ]') { Stop-Here 'Nothing installed.' }
    winget install --id Gyan.FFmpeg -e
    $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
    if (-not (Find-Tool 'ffplay')) { Stop-Here 'Installed, but not found yet: close this window and start the file again.' }
}
$ffmpeg = Find-Tool 'ffmpeg'
$ffplay = Find-Tool 'ffplay'

if (-not $Name) {
    $cams = @()
    foreach ($line in (& $ffmpeg -hide_banner -list_devices true -f dshow -i dummy 2>&1)) {
        if ("$line" -match '"([^"]+)"\s+\((video|none)\)') { $cams += $Matches[1] }
    }
    if ($cams.Count -eq 0) { Stop-Here 'No camera found. Plug the Skydroid in (data cable, not a charging cable) and start this again.' }
    if ($cams.Count -eq 1) { $Name = $cams[0] }
    else {
        Write-Host "`nCameras:" -ForegroundColor Cyan
        for ($i = 0; $i -lt $cams.Count; $i++) { Write-Host ("  {0}  {1}" -f ($i + 1), $cams[$i]) }
        $n = 0
        if (-not [int]::TryParse((Read-Host 'Number of the Skydroid'), [ref]$n) -or $n -lt 1 -or $n -gt $cams.Count) { Stop-Here 'No such number.' }
        $Name = $cams[$n - 1]
    }
}

Write-Host "`nOpening: $Name   (F = full screen, Q = close)" -ForegroundColor Green
& $ffplay -hide_banner -loglevel warning -f dshow -fflags nobuffer -flags low_delay -framedrop -sync ext -probesize 32 -analyzeduration 0 -an -window_title 'FPV low latency' -i "video=$Name"
if ($LASTEXITCODE -ne 0) { Stop-Here 'No picture: is VLC, OBS or the browser still using the camera?' }
