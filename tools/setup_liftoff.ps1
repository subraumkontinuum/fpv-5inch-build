# Liftoff + AI copilot setup for Windows (run "Setup Liftoff AI.bat", or: powershell -ExecutionPolicy Bypass -File setup_liftoff.ps1)
# 1. finds Python and installs what the ground station needs (pyserial, pygame, pyvjoy)
# 2. finds Liftoff (Steam library) and its settings folder, writes TelemetryConfiguration.json there (old file kept as .bak)
# 3. checks the vJoy driver (only opens the download page, installs nothing by itself)
# 4. writes "Start Liftoff AI.bat" next to this script and a shortcut on the desktop
# Nothing here needs admin rights.
param([switch]$NoPause, [switch]$NoShortcut)
$ErrorActionPreference = 'Continue'
$here = $PSScriptRoot
$LIFTOFF = 410340          # Steam app id of Liftoff: FPV Drone Racing
$MICRO = 1432320           # Liftoff: Micro Drones (picture and vJoy only, no telemetry checked)

function Say($t, $c = 'Gray') { Write-Host $t -ForegroundColor $c }
function Ok($t) { Say "  OK    $t" 'Green' }
function Warn($t) { Say "  NOTE  $t" 'Yellow' }
function Bad($t) { Say "  MISSING $t" 'Red' }

Say "`nFPV ground station: Liftoff + AI copilot setup`n" 'Cyan'

# 1 Python ------------------------------------------------------------------
Say '1. Python'
$py = $null
foreach ($c in @('python', 'py')) {
    $cmd = Get-Command $c -ErrorAction SilentlyContinue
    if (-not $cmd) { continue }
    $v = & $cmd.Source --version 2>&1                  # the Microsoft Store stub opens the store instead of printing a version
    if ($LASTEXITCODE -eq 0 -and "$v" -match 'Python 3') { $py = $cmd.Source; break }
}
if (-not $py) {
    Bad 'Python 3 (python.org, tick "Add python.exe to PATH"), then run this setup again'
    if (-not $NoPause) { Read-Host 'Enter to close' }
    exit 1
}
Ok ((& $py --version 2>&1) -join ' ')
& $py -m pip install --disable-pip-version-check -q pyserial pygame pyvjoy
if ($LASTEXITCODE -eq 0) { Ok 'pyserial, pygame, pyvjoy installed' } else { Warn 'pip had a problem (see above); the radio page still works, the vJoy bridge may not' }

# 2 Liftoff -----------------------------------------------------------------
Say "`n2. Liftoff"
$libs = @()
$steam = $null
if (Test-Path 'HKCU:\Software\Valve\Steam') { $steam = (Get-ItemProperty 'HKCU:\Software\Valve\Steam' -ErrorAction SilentlyContinue).SteamPath }
if ($steam) {
    $steam = $steam -replace '/', '\'
    $libs += $steam
    $vdf = Join-Path $steam 'steamapps\libraryfolders.vdf'
    if (Test-Path $vdf) {
        foreach ($m in [regex]::Matches((Get-Content $vdf -Raw), '"path"\s+"([^"]+)"')) { $libs += ($m.Groups[1].Value -replace '\\\\', '\') }
    }
}
$found = @{}
foreach ($l in ($libs | Select-Object -Unique)) {
    foreach ($id in @($LIFTOFF, $MICRO)) {
        $acf = Join-Path $l "steamapps\appmanifest_$id.acf"
        if ((Test-Path $acf) -and -not $found[$id]) {
            $dir = [regex]::Match((Get-Content $acf -Raw), '"installdir"\s+"([^"]+)"').Groups[1].Value
            $found[$id] = Join-Path $l "steamapps\common\$dir"
        }
    }
}
if ($found[$LIFTOFF]) { Ok "Liftoff installed: $($found[$LIFTOFF])" } else { Warn 'Liftoff not found in the Steam libraries (other store? fine, the settings folder below is what counts)' }
if ($found[$MICRO]) { Ok "Liftoff: Micro Drones installed: $($found[$MICRO]) (picture and vJoy work, telemetry not checked)" }

$cfgOut = & $py -c "import sys; sys.path.insert(0, r'$here'); import live_telemetry as L; print(L.liftoff_config(9001, L.LIFTOFF_DEFAULT) or '')" 2>&1
$cfgOut = ($cfgOut | Select-Object -Last 1)
if ($cfgOut -and (Test-Path $cfgOut)) { Ok "telemetry config written: $cfgOut (restart Liftoff if it is running)" }
else { Bad 'Liftoff settings folder (AppData\LocalLow\LuGus Studios\Liftoff): start Liftoff once, then run this setup again' }

# 3 vJoy --------------------------------------------------------------------
Say "`n3. vJoy (virtual joystick, needed for the AI to steer in the game)"
$vjoy = $false
foreach ($p in @("$env:ProgramFiles\vJoy\x64\vJoyInterface.dll", "${env:ProgramFiles(x86)}\vJoy\x64\vJoyInterface.dll")) { if ($p -and (Test-Path $p)) { $vjoy = $true } }
if (-not $vjoy) {
    $keys = @('HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*', 'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*')
    foreach ($k in $keys) { if (Get-ItemProperty $k -ErrorAction SilentlyContinue | Where-Object { $_.DisplayName -like 'vJoy*' }) { $vjoy = $true } }
}
if ($vjoy) {
    Ok 'vJoy driver installed. In "Configure vJoy": device 1, 8 axes, 32 buttons'
} else {
    Bad 'vJoy driver. Without it the AI only shows its steering (dry run)'
    if (-not $NoPause) {
        $a = Read-Host '  Open the vJoy download page now? (y/N)'
        if ($a -match '^[yYjJ]') { Start-Process 'https://github.com/BrunnerInnovation/vJoy/releases' }
    }
}

# 4 Start script ------------------------------------------------------------
Say "`n4. Start script"
$vj = ''
if ($vjoy) { $vj = ' --vjoy' }
$launch = ''
if ($found[$LIFTOFF]) { $launch = "start `"`" `"steam://rungameid/$LIFTOFF`"`r`n" }
$bat = Join-Path $here 'Start Liftoff AI.bat'
$lines = "@echo off`r`n" +
    "rem Written by setup_liftoff.ps1: starts Liftoff, the ground station and the page`r`n" +
    "cd /d `"%~dp0`"`r`n" +
    $launch +
    "start `"`" cmd /c `"timeout /t 3 >nul & start http://localhost:8080`"`r`n" +
    "`"$py`" live_telemetry.py --liftoff$vj`r`n" +
    "pause`r`n"
Set-Content -Path $bat -Value $lines -Encoding ASCII
Ok "$bat"
if (-not $NoShortcut) {
    try {
        $desk = [Environment]::GetFolderPath('Desktop')
        $sh = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $desk 'Liftoff AI.lnk'))
        $sh.TargetPath = $bat; $sh.WorkingDirectory = $here; $sh.Description = 'Liftoff + FPV ground station + AI copilot'
        $sh.Save()
        Ok 'desktop shortcut "Liftoff AI"'
    } catch { Warn 'no desktop shortcut (start the .bat directly)' }
}

Say "`nNext:" 'Cyan'
Say '  - Pocket on USB, choose "USB Joystick (HID)"; check the axes once:  python live_telemetry.py --vjoy-show'
Say '  - Liftoff: controller "vJoy Device" (not the Pocket), windowed or borderless'
Say '  - start "Liftoff AI", in the page: Game window -> Liftoff, copilot mode, Start, tick "steer for real"; SB down = AI helps'
if (-not $NoPause) { Read-Host "`nEnter to close" }
