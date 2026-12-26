# Applies one look: Apply.ps1 -Theme <id>   ("original" puts back what the user had)
param([Parameter(Mandatory)][string]$Theme)
$ErrorActionPreference='Continue'; $ProgressPreference='SilentlyContinue'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
. "$PSScriptRoot\Common.ps1"
$null=New-Item -ItemType Directory $Data -Force
$log="$Data\last.log"; "$(Get-Date -Format s) $Theme" | Set-Content $log
function Main {
  if(!([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole('Administrators')){ throw 'צריך להפעיל כמנהל' }
  $b0=[int](Get-CimInstance Win32_OperatingSystem).BuildNumber; if($b0 -lt 26100){ throw "נדרש Windows 11 גרסה 24H2 ומעלה (כאן: $b0)" }
  $ex=Get-CimInstance Win32_Process -Filter "name='explorer.exe'" | Select-Object -First 1; if($ex){ $o=(Invoke-CimMethod -InputObject $ex -MethodName GetOwnerSid).Sid; if($o -and $o -ne [Security.Principal.WindowsIdentity]::GetCurrent().User.Value){ throw 'התוכנה הופעלה בחשבון מנהל אחר. צריך להפעיל אותה מהחשבון שאותו רוצים לעצב, ושיהיו לו הרשאות מנהל' } }
  $rtl=Test-Rtl
  $prev= if(Test-Path "$Data\current.txt"){ Get-Content "$Data\current.txt" -TotalCount 1 }else{ 'original' }
  $all=@((Read-Json "$PSScriptRoot\themes.json").themes); $was=$all | Where-Object id -eq $prev
  if($Theme -eq 'original'){ Say 'מחזיר את העיצוב המקורי שלך'; Reset-Look $true; Restart-Explorer; Show-Taskbar; Set-Content "$Data\current.txt" 'original'; return }
  $t=$all | Where-Object id -eq $Theme; if(!$t){ throw "אין ערכה בשם $Theme" }
  Save-Baseline
  Install-Base ([bool]$t.openshell) ([bool]$t.retrobar)
  Say 'מנקה את הערכה הקודמת'; Reset-Look $false; Pause-Helpers
  Say 'מעתיק תמונות וסמלים'; $wall="$env:SystemRoot\Web\Wallpaper\Zikit\$($t.wall).jpg"; $null=New-Item -ItemType Directory (Split-Path $wall) -Force; Copy-Item "$PSScriptRoot\assets\wall\$($t.wall).jpg" $wall -Force
  $A="$Data\assets"; $null=New-Item -ItemType Directory $A -Force; foreach($d in 'logo','buttons','icons','apps'){ Copy-Tree "$PSScriptRoot\assets\$d" "$A\$d" }
  $mods=To-Hash $t.mods; $m=@{}
  foreach($k in $mods.Keys){ $h=To-Hash $mods[$k]; foreach($n in @($h.Keys)){ if($h[$n] -is [string]){ $h[$n]=$h[$n].Replace('%ASSETS%',$A) } }; $m[$k]=$h }
  # in a right-to-left Windows the buttons already sit on the left; moving them would send mirrored windows the other way
  if($rtl -and $m['caption-buttons-customizer']){ $m['caption-buttons-customizer']['buttons.moveButtons']=0 }
  if($t.icons){ $m['icon-resource-redirect']=@{iconTheme='';'themePaths[0]'="$A\icons\$($t.icons)";allResourceRedirect=0} }
  if($t.square){ $m['disable-rounded-corners']=@{} }
  Say 'מפעיל את רכיבי העיצוב'; Install-Mods $m; Restart-Windhawk
  Say 'צבעים, טפט וסמן עכבר'; if(!(Get-Process explorer -EA 0)){ Start-AsUser 'C:\Windows\explorer.exe' }; Apply-ThemeFile $t $wall; Set-Colors $t; Set-OfficeLook ([bool]$t.dark); Set-LockImage $wall
  Set-Reg "$Exp\Advanced" TaskbarAl ([int]($t.align -eq 'center')) DWord
  if($null -ne $t.search){ Set-Reg 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Search' SearchboxTaskbarMode ([int]$t.search) DWord }
  if($null -ne $t.taskview){ Set-Reg "$Exp\Advanced" ShowTaskViewButton ([int]$t.taskview) DWord }
  Send-Change 'ImmersiveColorSet'; Say 'תפריט התחל ושורת המשימות'
  $null=Wait-Mods $m.Keys; Get-Process explorer -EA 0 | Stop-Process -Force; Remove-Item "$env:LOCALAPPDATA\Microsoft\Windows\Explorer\iconcache_*.db" -Force -EA 0; Restart-Explorer; Wait-Mods $m.Keys | Where-Object { $_ -is [string] }
  Update-Mod 'caption-buttons-customizer'
  if($m['win10-1507-start-menu-recreation']){ Get-CimInstance Win32_Process -Filter "name='windhawk.exe'" | Where-Object { $_.CommandLine -notmatch '-service' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -EA 0 }; Start-AsUser "$WH\windhawk.exe" '-tray-only' }
  if($t.openshell){ Set-OpenShell $t.openshell "$A\logo\$($t.logo).png" }
  if($t.retrobar){ $rt="$env:LOCALAPPDATA\RetroBar\Themes"; $null=New-Item -ItemType Directory $rt -Force; Copy-Item "$PSScriptRoot\assets\retrobar\*" $rt -Recurse -Force -EA 0; $rs="$env:LOCALAPPDATA\RetroBar\Resources"; $null=New-Item -ItemType Directory $rs -Force; Copy-Item "$PSScriptRoot\assets\retrobar-res\*" $rs -Force; Set-RetroBar $t.retrobar }
  if($t.shell){ $dir=Split-Path $Shell; $null=New-Item -ItemType Directory $dir -Force; Copy-Item "$PSScriptRoot\bin\ZikitShell.exe" $dir -Force
    $c=$t.shell | ConvertTo-Json -Depth 12; Save-Text "$Data\shell.json" $c.Replace('%ASSETS%',$A.Replace('\','\\')); Set-Reg $Run ZikitShell "`"$Shell`""; Start-AsUser $Shell }
  if(!$t.shell -and !$t.retrobar){ Show-Taskbar }
  Set-Content "$Data\current.txt" $t.id }
$code=0
# Windows opens its own Settings page whenever a theme file is applied, sometimes late; it would cover our window
function Close-Settings { foreach($i in 1..3){ Get-Process SystemSettings -EA 0 | Stop-Process -Force -EA 0; Start-Sleep 1 } }
try { Main *>&1 | ForEach-Object { "$_"; "$_" | Add-Content $log -Encoding UTF8 }; Close-Settings; '@@DONE' } catch { Close-Settings; "@@ERROR $_"; "ERROR $_ $($_.ScriptStackTrace)" | Add-Content $log -Encoding UTF8; $code=1 }
exit $code
