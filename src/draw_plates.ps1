param([Parameter(Mandatory=$true)][string]$Destination)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
function New-Plate($Name,$Width,$Height,$Background,$Foreground,$Japanese){
    $bitmap=[Drawing.Bitmap]::new($Width,$Height,[Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $graphics=[Drawing.Graphics]::FromImage($bitmap)
    $textBrush=[Drawing.SolidBrush]::new($Foreground)
    $format=[Drawing.StringFormat]::new()
    try {
        $graphics.Clear($Background)
        $graphics.TextRenderingHint='AntiAliasGridFit'
        $format.Alignment='Center'
        $format.LineAlignment='Center'
        function Write-Label($Value,$Size,$X,$Y,$Family){
            $font=[Drawing.Font]::new($Family,[single]$Size,[Drawing.FontStyle]::Bold,[Drawing.GraphicsUnit]::Pixel)
            try {
                if ($font.Name -ne $Family) { throw "Missing font $Family" }
                $graphics.DrawString($Value,$font,$textBrush,[Drawing.PointF]::new($X,$Y),$format)
            } finally { $font.Dispose() }
        }
        if ($Japanese) {
            Write-Label (([string][char]0x54c1)+[char]0x5ddd+' 299') 54 256 51 'Yu Gothic UI'
            Write-Label ([string][char]0x3059) 64 63 173 'Yu Gothic UI'
            Write-Label '12-34' 130 300 162 'Yu Gothic UI'
        } else {
            Write-Label 'EU00 ZZO' 338 1024 255 'Arial'
        }
        $bitmap.Save((Join-Path $Destination ($Name+'.bmp')),[Drawing.Imaging.ImageFormat]::Bmp)
    } finally {
        $format.Dispose()
        $textBrush.Dispose()
        $graphics.Dispose()
        $bitmap.Dispose()
    }
}
New-Plate plate_jp 512 256 ([Drawing.Color]::WhiteSmoke) ([Drawing.Color]::FromArgb(13,69,53)) $true
New-Plate plate_uk_front 2048 512 ([Drawing.Color]::WhiteSmoke) ([Drawing.Color]::Black) $false
New-Plate plate_uk_rear 2048 512 ([Drawing.Color]::FromArgb(255,211,36)) ([Drawing.Color]::Black) $false
function New-Wordmark($Name) {
    $bitmap=[Drawing.Bitmap]::new(1024,128,[Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $graphics=[Drawing.Graphics]::FromImage($bitmap)
    $font=[Drawing.Font]::new('Arial',110,[Drawing.FontStyle]::Bold,[Drawing.GraphicsUnit]::Pixel)
    $format=[Drawing.StringFormat]::new()
    try {
        $graphics.Clear([Drawing.Color]::Transparent)
        $graphics.TextRenderingHint='AntiAliasGridFit'
        $format.Alignment='Center'
        $format.LineAlignment='Center'
        if ($Name -eq 'badge_front_text') {
            $graphics.ScaleTransform(1.94,1.12)
            $x=0
            foreach($letter in 'E','U','Z','O') {
                $graphics.DrawString($letter,$font,[Drawing.Brushes]::WhiteSmoke,[Drawing.PointF]::new([single]((190+210*$x)/1.94),66),$format)
                $x++
            }
        } else {
        $size=$graphics.MeasureString('EUZO',$font)
        $graphics.ScaleTransform([single](950/$size.Width),1)
        $graphics.DrawString('EUZO',$font,[Drawing.Brushes]::WhiteSmoke,[Drawing.PointF]::new([single](512*$size.Width/950),64),$format)
        }
        $bitmap.Save((Join-Path $Destination ($Name+'.bmp')),[Drawing.Imaging.ImageFormat]::Bmp)
    } finally {
        $format.Dispose()
        $font.Dispose()
        $graphics.Dispose()
        $bitmap.Dispose()
    }
}
foreach($name in 'badge_front_text','badge_rear_text','badge_side_text') { New-Wordmark $name }
