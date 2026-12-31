$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$modelsDir = Join-Path $root "models"
$outPath = Join-Path $root "models.js"

$files = Get-ChildItem -Path $modelsDir -Filter "*.glb" | Sort-Object Name
if ($files.Count -eq 0) {
  throw "No .glb files found in $modelsDir"
}

$sb = [System.Text.StringBuilder]::new()
[void]$sb.AppendLine("window.MOTO_MODELS = {")
for ($i = 0; $i -lt $files.Count; $i++) {
  $f = $files[$i]
  $id = [System.IO.Path]::GetFileNameWithoutExtension($f.Name)
  $b64 = [Convert]::ToBase64String([System.IO.File]::ReadAllBytes($f.FullName))
  $comma = if ($i -lt $files.Count - 1) { "," } else { "" }
  [void]$sb.AppendLine("  `"$id`": `"$b64`"$comma")
}
[void]$sb.AppendLine("};")

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($outPath, $sb.ToString(), $utf8NoBom)

$sizeMB = [Math]::Round((Get-Item $outPath).Length / 1MB, 2)
Write-Output ("Wrote " + $outPath + " (" + $files.Count + " models, " + $sizeMB + " MB)")
