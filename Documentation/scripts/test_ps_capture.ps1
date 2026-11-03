Add-Type -AssemblyName System.Drawing, System.Windows.Forms
try {
    $bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap $bounds.Width, $bounds.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
    $bmp.Save('C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai\Documentation\screenshots\test_ps.png')
    Write-Output "PowerShell CopyFromScreen succeeded! Size: $($bounds.Width)x$($bounds.Height)"
} catch {
    Write-Output "PowerShell capture failed: $_"
}
