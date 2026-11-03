$pptxPath = "C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai\Documentation\ThreatScan_AI_Capstone_Presentation.pptx"
$pdfPath  = "C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai\Documentation\ThreatScan_AI_Capstone_Presentation.pdf"

Write-Host "Starting PowerPoint Application..."
$ppt = New-Object -ComObject PowerPoint.Application

try {
    Write-Host "Opening $pptxPath ..."
    # Open(FileName, ReadOnly, Untitled, WithWindow)
    $presentation = $ppt.Presentations.Open($pptxPath, [Microsoft.Office.Core.MsoTriState]::msoTrue, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse)
    
    Write-Host "Saving as PDF: $pdfPath ..."
    # 32 = ppSaveAsPDF
    $presentation.SaveAs($pdfPath, 32)
    $presentation.Close()
    Write-Host "PowerPoint PDF export successful!"
}
catch {
    Write-Error $_
}
finally {
    $ppt.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($ppt) | Out-Null
    [System.GC]::Collect()
    [System.GC]::WaitForPendingFinalizers()
}
