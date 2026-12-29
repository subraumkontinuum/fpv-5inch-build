<# :
@echo off
rem Double-click: shows every COM port, tries to open it and reads 3 seconds. Changes nothing. The result is also copied to the clipboard.
set "SELF=%~f0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-Expression (Get-Content -LiteralPath $env:SELF -Raw)"
pause
exit /b
#>
$out = @()
$out += 'COM PORTS'
$dev = @(Get-CimInstance Win32_PnPEntity -ErrorAction SilentlyContinue | Where-Object { $_.Name -match '\(COM\d+\)' })
foreach ($d in $dev) { $out += "  $($d.Name)  [$($d.Status), code $($d.ConfigManagerErrorCode)]  $($d.DeviceID)" }
if ($dev | Where-Object { $_.ConfigManagerErrorCode }) { $out += "  -> code other than 0: the port is not busy, its Windows driver did not start (Device Manager: uninstall the device, replug)" }
if ($dev.Count -eq 0) { $out += '  none found' }
$out += ''
$out += 'OPEN TEST'
foreach ($n in ([System.IO.Ports.SerialPort]::GetPortNames() | Sort-Object -Unique)) {
    Write-Host "testing $n ..."
    $p = New-Object System.IO.Ports.SerialPort $n, 115200
    $p.DtrEnable = $true
    try {
        $p.Open()
        Start-Sleep -Seconds 3
        $t = $p.ReadExisting()
        $p.Close()
        if ($t) { $out += "  $n OPEN, data: " + $t.Substring(0, [Math]::Min(300, $t.Length)) } else { $out += "  $n OPEN, but no data" }
    } catch {
        $e = $_.Exception.GetBaseException()
        $out += "  $n ERROR: $($e.GetType().Name): $($e.Message)"
    }
}
$out += ''
$out += 'RUNNING PROGRAMS THAT OFTEN HOLD A PORT'
$names = 'betaflight|inav|cura|orca|prusa|bambu|slicer|companion|edgetx|arduino|putty|python|chrome|msedge|firefox|opera|brave|elrs|expresslrs|meshtastic|esphome|joystick|liftoff'
$run = @(Get-Process | Where-Object { $_.ProcessName -match $names } | Group-Object ProcessName)
foreach ($r in $run) { $out += "  $($r.Name) ($($r.Count))" }
if ($run.Count -eq 0) { $out += '  none' }
Write-Host ''
$out | ForEach-Object { Write-Host $_ }
try { ($out -join "`r`n") | Set-Clipboard; Write-Host "`nCopied to the clipboard: paste it with Ctrl+V." -ForegroundColor Green } catch { }
