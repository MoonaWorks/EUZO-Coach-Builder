param([ValidateSet('setup','build')][string]$Action)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
$cfg=Join-Path $root 'config.json'
$actionLabel=$Action.ToUpperInvariant()
$stage='Starting log'
$target=Join-Path $root 'logs'
$log=$null
function Record([string]$message) {
 [IO.File]::AppendAllText($log,((Get-Date -Format o)+' '+$message+[Environment]::NewLine),[Text.Encoding]::UTF8)
}
Write-Host 'EUZO Coach Builder 0.1.0'
Write-Host 'Created by MoonaWorks'
Write-Host ''
function FullPath([string]$value) {
 if (!$value) { return '' }
 $v=[Environment]::ExpandEnvironmentVariables($value)
 $v=$v.Replace('/','\')
 if ($v -match '^\\\\\?\\UNC\\') {$v='\\'+$v.Substring(8)}
 elseif ($v -match '^\\\\\?\\[A-Za-z]:\\') {$v=$v.Substring(4)}
 elseif ($v -match '^\\\\[?.]\\') {throw "Unsupported Windows device path: $v"}
 if (![IO.Path]::IsPathRooted($v)) { $v=Join-Path $root $v }
 return [IO.Path]::GetFullPath($v)
}
function ReadConfiguration([string]$path) {
 $raw=[IO.File]::ReadAllText($path)
 # Only path fields accept literal Windows separators. Normalize them before JSON parsing.
 $fields='blender|game|user_data|stock|pix|extractor|conversion|work|temp|logs|output'
 $pattern='(?m)("('+$fields+')"\s*:\s*")([^"\r\n]*)(")'
 $normalized=[regex]::Replace($raw,$pattern,{
  param($match)
  $value=$match.Groups[3].Value
  $unc=$value.StartsWith('\\')
  $value=[regex]::Replace($value,'\\+','\\')
  if ($unc) { $value='\\'+$value }
  return $match.Groups[1].Value+$value+$match.Groups[4].Value
 })
 return ConvertFrom-Json -InputObject $normalized
}
function PickPath($title,$choices,$suffix) {
 $found=@($choices | Where-Object { $_ -and [IO.File]::Exists((Join-Path $_ $suffix)) } | Sort-Object -Unique)
 if ($found.Count -eq 1) {return $found[0]}
 if ($found.Count -gt 1) {
  for ($i=0;$i -lt $found.Count;$i++) {Write-Host ($i+1) $found[$i]}
  $n=[int](Read-Host "Select $title number")
  if ($n -lt 1 -or $n -gt $found.Count) {throw 'Invalid selection'}
  return $found[$n-1]
 }
 return ''
}
function AskPath($title) {
 $v=(Read-Host "Full path to $title").Trim().Trim('"')
 if (!$v -or ![IO.Path]::IsPathRooted($v)) {throw 'Absolute path required'}
 return FullPath $v
}
function Folder($p) {
 if ([IO.Directory]::Exists($p) -and (([IO.File]::GetAttributes($p) -band [IO.FileAttributes]::ReparsePoint) -ne 0)) {throw "Redirected directory: $p"}
 [void][IO.Directory]::CreateDirectory($p)
}
function Discover($c) {
 $libraries=@()
 foreach ($key in @('HKCU:\Software\Valve\Steam','HKLM:\SOFTWARE\WOW6432Node\Valve\Steam')) {
  $reg=Get-ItemProperty -LiteralPath $key -ErrorAction SilentlyContinue
  foreach ($dir in @($reg.SteamPath,$reg.InstallPath)) {
   if (!$dir) {continue}
   $libraries+=$dir
   $vdf=Join-Path $dir 'steamapps\libraryfolders.vdf'
   if ([IO.File]::Exists($vdf)) {
    foreach ($line in [IO.File]::ReadAllLines($vdf)) {
     if ($line -match '^\s*"path"\s*"([^"]+)"') {$libraries+=$Matches[1].Replace('\\','\')}
    }
   }
  }
 }
 $games=@($libraries|ForEach-Object { Join-Path $_ 'steamapps\common\Euro Truck Simulator 2' })
 $c.game=PickPath 'ETS2' $games 'dlc_bus.scs'
 if (!$c.game) {$c.game=AskPath 'ETS2 archive directory'}
 $c.user_data=Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Euro Truck Simulator 2'
 $bl=@((Join-Path $env:ProgramFiles 'Blender Foundation\Blender 3.6'))
 $bl+=@(Get-Command blender.exe -CommandType Application -All -ErrorAction SilentlyContinue|ForEach-Object {Split-Path -Parent $_.Source})
 $bl+=@($libraries|ForEach-Object { Join-Path $_ 'steamapps\common\Blender' })
 $bl+=@(Get-ItemProperty 'HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*' -ErrorAction SilentlyContinue|Where-Object {$_.DisplayName -like 'Blender*'}|ForEach-Object {$_.InstallLocation})
 $bp=PickPath 'Blender 3.6.23' $bl '3.6\python\bin\python.exe'
 if ($bp) {$c.blender=Join-Path $bp 'blender.exe'} else {$c.blender=AskPath 'Blender 3.6.23 blender.exe'}
}

function DiscoverTool($title, $exeName, $relative) {
 $candidates=@(Get-Command $exeName -CommandType Application -All -ErrorAction SilentlyContinue |
    ForEach-Object {
      $parent=Split-Path -Parent $_.Source
      if ($relative -eq $exeName) {$parent} else {[IO.Path]::GetFullPath((Join-Path $parent '..\..\..'))}
    })
 $found=PickPath $title $candidates $relative
 if ($found) {return $found}
 return ''
}

try {
 Folder $target
 $log=Join-Path $target ('run-'+[guid]::NewGuid().ToString('N')+'.log')
 Record "EUZO Coach Builder 0.1.0 | Created by MoonaWorks | $actionLabel"
 Write-Host "[$actionLabel] Log: $log"
 $stage='Checking configuration'
 $target=$cfg
 Record "Starting $stage | $target"
 $fresh=![IO.File]::Exists($cfg)
 if ($fresh -and $Action -ne 'setup') {throw 'Run setup.bat first.'}
 if ($fresh) {
  $template=Join-Path $root 'config.example.json'
  $c=ReadConfiguration $template
  if ((Read-Host 'Setup mode: press Enter for guided setup, or enter M for manual JSON') -eq 'M') {
    [IO.File]::Copy($template,$cfg,$false)
    Write-Host 'Created config.json. Set the paths as shown in README.ja.md, then run setup.bat again.'
    Record 'Created config.json for manual setup.'
   exit 0
  }
  Discover $c
  $c.stock=AskPath 'separate stock cache directory'
  foreach ($row in @(@('pix','ConverterPIX executable','converter_pix.exe'),
                      @('extractor','SCS Extractor executable','scs_extractor.exe'))) {
    $key,$title,$exeName=$row
    $found=DiscoverTool $title $exeName $exeName
    if ($found) {$c.$key=Join-Path $found $exeName}
    elseif ($key -eq 'extractor') {
      $value=(Read-Host 'SCS Extractor executable (Enter to skip if stock is already complete)').Trim().Trim('"')
      if ($value) {$c.$key=$value}
    } else {$c.$key=AskPath $title}
  }
  $c.conversion=DiscoverTool 'SCS Conversion Tools directory' 'resconvert.exe' 'bin\win_x64\tools\resconvert.exe'
  if (!$c.conversion) {$c.conversion=AskPath 'SCS Conversion Tools 2.21 directory'}
 } else {
  $c=ReadConfiguration $cfg
 }

 $missing=@()
 foreach ($row in @(@('game','ETS2 installation directory','dlc_bus.scs'),
                     @('conversion','Conversion Tools directory','bin\win_x64\tools\resconvert.exe'))) {
  $key,$label,$child=$row
  $value=FullPath $c.$key
  if (!$value -or !(Test-Path -LiteralPath (Join-Path $value $child) -PathType Leaf)) {
    $missing+= "$key expects $label containing $child"
  }
 }
 foreach ($key in @('blender','pix')) {
  $value=FullPath $c.$key
  if (!$value -or !(Test-Path -LiteralPath $value -PathType Leaf)) {$missing+= "$key expects the executable file path"}
 }
 foreach ($key in @('user_data','stock')) {
  if (!$c.$key) {$missing+= "$key expects a directory path"}
 }
 if ($missing) {throw ("Missing or invalid configuration entries in config.json" + [Environment]::NewLine + ($missing -join [Environment]::NewLine))}
 if ($fresh) {
  $stream=[IO.File]::Open($cfg,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write)
  try {
    $bytes=[Text.Encoding]::UTF8.GetBytes(($c|ConvertTo-Json))
    $stream.Write($bytes,0,$bytes.Length)
  } finally {$stream.Dispose()}
 }
 $stage='Checking required tools'
 $exe=FullPath $c.blender
 if (![IO.Path]::IsPathRooted($exe)) { $exe=Join-Path $root $exe }
 $py=Join-Path (Split-Path -Parent $exe) '3.6\python\bin\python.exe'
 $target=$py
 if (!(Test-Path -LiteralPath $py -PathType Leaf)) { throw 'Blender 3.6.23 bundled Python is missing.' }
 $env:PYTHONDONTWRITEBYTECODE='1'
 $env:PYTHONUTF8='1'
 $env:EUZO_RUN_LOG=$log
 $env:EUZO_CONFIGURATION=ConvertTo-Json -InputObject $c -Compress
 $stage='Running builder'
 & $py -B -X utf8 (Join-Path $PSScriptRoot 'main.py') $Action
 $result=$LASTEXITCODE
 Record "Builder exit code=$result"
 exit $result
} catch {
 $message="[$actionLabel] Error in ${stage}: $($_.Exception.GetType().FullName): $($_.Exception.Message)"
 if ($log) {Record "$message | target=$target | $($_.ScriptStackTrace)"}
 [Console]::Error.WriteLine($message)
 exit 1
}
