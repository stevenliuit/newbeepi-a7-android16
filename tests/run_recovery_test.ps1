$ErrorActionPreference = 'Stop'
$log = 'D:\temp\NewBeePi-A7\recovery_wipe_serial.txt'
$sp = New-Object System.IO.Ports.SerialPort COM13,1500000,None,8,One
$sp.ReadTimeout = 50
$sp.ReadBufferSize = 65536
$sp.Open()
$sp.DiscardInBuffer()
$sw = New-Object System.IO.StreamWriter($log, $false)
$sw.WriteLine("=== start $(Get-Date -Format o) ===")
& adb reboot | Out-Null
$sawGone = $false
$adbBack = $false
$start = Get-Date
$deadline = $start.AddSeconds(240)
while ((Get-Date) -lt $deadline) {
    try {
        $n = $sp.BytesToRead
        if ($n -gt 0) {
            $s = $sp.ReadExisting()
            $sw.Write($s)
        }
    } catch { }
    $d = (& adb devices 2>$null) -join "`n"
    if (-not $sawGone) {
        if ($d -notmatch '\tdevice') {
            $sawGone = $true
            $sw.WriteLine("`r`n=== ADB GONE $(Get-Date -Format o) ===")
            $sw.Flush()
        }
    } else {
        if ($d -match '\tdevice') {
            $adbBack = $true
            $sw.WriteLine("`r`n=== ADB BACK $(Get-Date -Format o) ===")
            Start-Sleep -Milliseconds 1500
            try {
                $n = $sp.BytesToRead
                if ($n -gt 0) { $sw.Write($sp.ReadExisting()) }
            } catch { }
            break
        }
    }
    Start-Sleep -Milliseconds 50
}
$elapsed = [int]((Get-Date) - $start).TotalSeconds
$sw.WriteLine("`r`n=== END $(Get-Date -Format o) adbBack=$adbBack elapsed=${elapsed}s ===")
$sw.Flush()
$sw.Close()
$sp.Close()
Write-Output "DONE adbBack=$adbBack elapsed=${elapsed}s log=$log"
