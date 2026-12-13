param(
  [double]$Factor = 0.88
)

Add-Type -AssemblyName System.Drawing
$root = Join-Path $PSScriptRoot '..\apps\web\public\assets\comics'
$tempRoot = Join-Path $PSScriptRoot '..\.fga\comic-grade'
New-Item -ItemType Directory -Force -Path $tempRoot | Out-Null

Get-ChildItem -LiteralPath $root -Filter '*generated_sepia.png' -File | ForEach-Object {
  $source = [System.Drawing.Bitmap]::new($_.FullName)
  $targetPath = Join-Path $tempRoot $_.Name
  $target = [System.Drawing.Bitmap]::new($source.Width, $source.Height, [System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
  for ($y = 0; $y -lt $source.Height; $y++) {
    for ($x = 0; $x -lt $source.Width; $x++) {
      $pixel = $source.GetPixel($x, $y)
      $target.SetPixel($x, $y, [System.Drawing.Color]::FromArgb(
        [Math]::Min(255, [Math]::Round($pixel.R * $Factor)),
        [Math]::Min(255, [Math]::Round($pixel.G * $Factor)),
        [Math]::Min(255, [Math]::Round($pixel.B * $Factor))))
    }
  }
  $target.Save($targetPath, [System.Drawing.Imaging.ImageFormat]::Png)
  $target.Dispose()
  $source.Dispose()
  Move-Item -LiteralPath $targetPath -Destination $_.FullName -Force
}

Remove-Item -LiteralPath $tempRoot -Recurse -Force
Write-Output "Graded generated comic sheets with luminance factor $Factor"
