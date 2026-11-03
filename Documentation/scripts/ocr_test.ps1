$source = @"
using System;
using System.IO;
using System.Threading.Tasks;
using Windows.Graphics.Imaging;
using Windows.Media.Ocr;
using Windows.Storage;

public class WinOcr {
    public static string ExtractText(string path) {
        return ExtractTextAsync(path).GetAwaiter().GetResult();
    }

    private static async Task<string> ExtractTextAsync(string path) {
        var file = await StorageFile.GetFileFromPathAsync(path);
        using (var stream = await file.OpenAsync(FileAccessMode.Read)) {
            var decoder = await BitmapDecoder.CreateAsync(stream);
            var bmp = await decoder.GetSoftwareBitmapAsync();
            var engine = OcrEngine.TryCreateFromUserProfileLanguages();
            var res = await engine.RecognizeAsync(bmp);
            return res.Text;
        }
    }
}
"@

$winmdPaths = @(
    "C:\Windows\System32\WinMetadata\Windows.Foundation.winmd",
    "C:\Windows\System32\WinMetadata\Windows.Graphics.winmd",
    "C:\Windows\System32\WinMetadata\Windows.Media.winmd",
    "C:\Windows\System32\WinMetadata\Windows.Storage.winmd"
)

Add-Type -TypeDefinition $source -Language CSharp -ReferencedAssemblies $winmdPaths

for ($i = 1; $i -le 5; $i++) {
    $p = "C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai\Documentation\scripts\inspect_user_ext_$i.png"
    Write-Output "================ IMAGE $i ================"
    $txt = [WinOcr]::ExtractText($p)
    Write-Output $txt
}
