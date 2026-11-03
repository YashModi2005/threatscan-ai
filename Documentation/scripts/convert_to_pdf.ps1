$docxPath = "C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai\Documentation\Capstone_Project_II_Documentation.docx"
$pdfPath  = "C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai\Documentation\Capstone_Project_II_Documentation.pdf"

Write-Host "Starting Word Application..."
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0

try {
    Write-Host "Opening $docxPath ..."
    $doc = $word.Documents.Open($docxPath)
    Write-Host "Updating Fields..."
    $doc.Fields.Update()
    foreach ($toc in $doc.TablesOfContents) {
        $toc.Update()
    }
    Write-Host "Saving as PDF: $pdfPath ..."
    # 17 = wdFormatPDF
    $doc.SaveAs([ref]$pdfPath, [ref]17)
    $doc.Close([ref]$false)
    Write-Host "PDF export successful!"
}
catch {
    Write-Error $_
}
finally {
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
    [System.GC]::Collect()
    [System.GC]::WaitForPendingFinalizers()
}
