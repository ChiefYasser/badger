# FR : Construit l'image ISO « cidata » (source de donnees cloud-init NoCloud) avec l'API IMAPI2 native
#      de Windows : aucun outil a installer. Le dossier source contient user-data, meta-data et
#      network-config. Usage : powershell -File make-cidata.ps1 <dossier_source> <cidata.iso>
# EN : Builds the "cidata" ISO image (cloud-init NoCloud datasource) with Windows' native IMAPI2 API:
#      nothing to install. The source folder holds user-data, meta-data and network-config.
#      Usage: powershell -File make-cidata.ps1 <source_folder> <cidata.iso>
param(
    [Parameter(Mandatory = $true)][string]$Source,
    [Parameter(Mandatory = $true)][string]$Target
)

# FR : Le flux COM IStream n'est pas lisible directement depuis PowerShell : petit assistant C#.
# EN : The COM IStream cannot be read directly from PowerShell: small C# helper.
$params = New-Object CodeDom.Compiler.CompilerParameters
$params.CompilerOptions = "/unsafe"
Add-Type -CompilerParameters $params -TypeDefinition @"
public class BadgerIsoWriter {
    public unsafe static void Write(string path, object stream, int blockSize, int totalBlocks) {
        int bytes = 0;
        byte[] buffer = new byte[blockSize];
        System.IntPtr pointer = (System.IntPtr)(&bytes);
        System.IO.FileStream output = System.IO.File.OpenWrite(path);
        System.Runtime.InteropServices.ComTypes.IStream input = stream as System.Runtime.InteropServices.ComTypes.IStream;
        while (totalBlocks-- > 0) {
            input.Read(buffer, blockSize, pointer);
            output.Write(buffer, 0, bytes);
        }
        output.Flush();
        output.Close();
    }
}
"@

# FR : IMAPI2 ecrit un fichier temporaire dans TEMP ; lance depuis WSL, cette variable peut manquer et
#      plusieurs VMs sont construites en parallele : dossier temporaire propre a chaque image.
# EN : IMAPI2 writes a stash file in TEMP; launched from WSL that variable may be missing and several VMs
#      are built in parallel: temporary folder specific to each image.
$stash = Join-Path (Split-Path -Parent $Target) "cidata-tmp"
New-Item -ItemType Directory -Force -Path $stash | Out-Null
$env:TEMP = $stash
$env:TMP = $stash

$image = New-Object -ComObject IMAPI2FS.MsftFileSystemImage
# FR : 1 = ISO9660, 2 = Joliet : les deux pour les noms de fichiers avec tiret. / EN : 1 = ISO9660, 2 = Joliet.
$image.FileSystemsToCreate = 3
$image.VolumeName = "cidata"
$image.Root.AddTree($Source, $false)
$result = $image.CreateResultImage()
[BadgerIsoWriter]::Write($Target, $result.ImageStream, $result.BlockSize, $result.TotalBlocks)
Write-Output "cidata.iso : $((Get-Item $Target).Length) octets / bytes"
