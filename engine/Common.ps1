# Shared building blocks for every look. Everything here is undone by Reset-Look.
$Data="$env:ProgramData\Zikit"; $Base="$Data\baseline"; $Bin="$Data\bin"
$WH='C:\Program Files\Windhawk'; $OSH='C:\Program Files\Open-Shell\StartMenu.exe'; $RB='C:\Program Files\RetroBar\RetroBar.exe'; $Shell="$env:ProgramFiles\Zikit\ZikitShell.exe"
$MM='HKLM:\SOFTWARE\Windhawk\Engine\Mods'; $Exp='HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer'; $Run='HKCU:\Software\Microsoft\Windows\CurrentVersion\Run'
$Pers='HKCU:\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize'; $Dwm='HKCU:\Software\Microsoft\Windows\DWM'
$NS='http://schemas.microsoft.com/winfx/2006/xaml/presentation'
function Say($t){ Write-Output "@@STEP $t" }
function Ensure-Key($k){ if(!(Test-Path -LiteralPath $k)){ New-Item $k -Force | Out-Null } }
function Set-Reg($k,$n,$v,$t='String'){ Ensure-Key $k; New-ItemProperty -LiteralPath $k -Name $n -Value $v -PropertyType $t -Force | Out-Null }
function Read-Json($p){ [IO.File]::ReadAllText($p) | ConvertFrom-Json }
function Save-Text($p,$t){ $null=New-Item -ItemType Directory (Split-Path $p) -Force; [IO.File]::WriteAllText($p,$t,(New-Object Text.UTF8Encoding $false)) }

Add-Type -Namespace WF -Name N -MemberDefinition @'
[DllImport("uxtheme.dll",EntryPoint="#65",CharSet=CharSet.Unicode)] public static extern int SetVisualStyle(string file,string color,string size,int flags);
[DllImport("user32.dll",EntryPoint="GetWindowLongPtrW")] public static extern IntPtr GetLong(IntPtr h,int i);
[StructLayout(LayoutKind.Sequential)] public struct ABD { public int cb; public IntPtr h; public int m,e,l,t,r,b; public IntPtr p; }
[DllImport("shell32.dll")] static extern IntPtr SHAppBarMessage(int m,ref ABD d);
public static void AutoHide(bool on){ ABD d=new ABD(); d.cb=Marshal.SizeOf(typeof(ABD)); d.h=FindWindow("Shell_TrayWnd",null); d.p=(IntPtr)(on?1:2); SHAppBarMessage(10,ref d); }
[DllImport("user32.dll",CharSet=CharSet.Unicode)] public static extern IntPtr FindWindow(string c,string t);
[DllImport("user32.dll",CharSet=CharSet.Unicode)] public static extern bool SystemParametersInfo(int a,int b,string c,int d);
[DllImport("user32.dll",CharSet=CharSet.Unicode)] public static extern IntPtr SendMessageTimeout(IntPtr h,int m,IntPtr w,string l,int f,int t,out IntPtr r);
'@
function Test-Rtl { $h=[WF.N]::FindWindow('Shell_TrayWnd',$null); if($h -ne [IntPtr]::Zero){ return [bool]([WF.N]::GetLong($h,-20).ToInt64() -band 0x400000) }; (Get-UICulture).TextInfo.IsRightToLeft }
# unchanged files are skipped, because a running program may still hold them
function Copy-Tree($from,$to){ if(Test-Path $from){ $null=& robocopy.exe $from $to /E /R:1 /W:1 /NFL /NDL /NJH /NJS /NP } }
function Send-Change($what){ $r=[IntPtr]::Zero; $null=[WF.N]::SendMessageTimeout([IntPtr]0xffff,0x1A,[IntPtr]::Zero,$what,2,1500,[ref]$r) }

# Starts a program as the signed-in user without administrator rights (this script itself runs elevated).
function Start-AsUser($exe,$arg=''){
  $a= if($arg){ New-ScheduledTaskAction -Execute $exe -Argument $arg -WorkingDirectory (Split-Path $exe) }else{ New-ScheduledTaskAction -Execute $exe -WorkingDirectory (Split-Path $exe) }
  $p=New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
  $s=New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero)
  Register-ScheduledTask ZikitStart -Action $a -Principal $p -Settings $s -Force | Out-Null; Start-ScheduledTask ZikitStart; Start-Sleep 2
  Unregister-ScheduledTask ZikitStart -Confirm:$false -ErrorAction SilentlyContinue }

# ---------------------------------------------------------------- programs
function Install-Base([bool]$needOpenShell,[bool]$needRetroBar){
  if(!(Test-Path "$WH\windhawk.exe")){ Say 'מתקין את Windhawk'; $q=Start-Process "$PSScriptRoot\bin\windhawk_setup.exe" '/S' -PassThru; $null=$q.WaitForExit(180000)
    Remove-Item 'C:\Users\Public\Desktop\Windhawk.lnk' -EA 0; Start-Sleep 3
    # its installer picks Arabic on a Hebrew Windows (there is no Hebrew translation)
    $ws='HKLM:\SOFTWARE\Windhawk\Settings'; Set-Reg $ws Language en; Set-Reg $ws HideTrayIcon 1 DWord; Set-Reg $ws DontAutoShowToolkit 1 DWord }
  if(!(Test-Path "$WH\windhawk.exe")){ throw 'התקנת Windhawk נכשלה' }
  $es='HKLM:\SOFTWARE\Windhawk\Engine\Settings'; Set-Reg $es Include 'dwm.exe|winlogon.exe|logonui.exe'
  if($needOpenShell -and !(Test-Path $OSH)){ Say 'מתקין את Open-Shell'; foreach($turn in 1..30){ $q=Start-Process "$PSScriptRoot\bin\OpenShellSetup_4_4_198.exe" '/qn ADDLOCAL=StartMenu,ClassicExplorer' -PassThru; $null=$q.Handle; $null=$q.WaitForExit(180000); if($q.ExitCode -ne 1618){ break }; Start-Sleep 10 } }   # 1618: another installation (Edge, on a new system) is still running
  if($needRetroBar){
    if(!(Test-Path $RB)){ Expand-Archive "$PSScriptRoot\bin\RetroBar.Portable.zip" "$env:TEMP\rb" -Force; $null=New-Item -ItemType Directory (Split-Path $RB) -Force; Copy-Item "$env:TEMP\rb\64-bit\*" (Split-Path $RB) -Recurse -Force }
    if(!(Test-Path 'C:\Program Files\dotnet\shared\Microsoft.WindowsDesktop.App\10.*')){ Say 'מוריד את ‎.NET 10 מ-Microsoft'
      $f="$env:TEMP\windowsdesktop-runtime-10.exe"; & curl.exe -sSL --retry 3 -o $f https://aka.ms/dotnet/10.0/windowsdesktop-runtime-win-x64.exe
      $g=Get-AuthenticodeSignature $f; if($g.Status -ne 'Valid' -or $g.SignerCertificate.Subject -notmatch 'O=Microsoft Corporation'){ throw 'ההורדה של ‎.NET 10 נכשלה או שהחתימה אינה תקינה' }
      $q=Start-Process $f '/install /quiet /norestart' -PassThru; $null=$q.WaitForExit(300000) } } }

# ---------------------------------------------------------------- Windhawk mods
$ModDefs=Read-Json "$PSScriptRoot\mods\mods.json"
# Ids: @{ 'mod-id' = @{ setting = value } }. Compiled files are cached by source hash, so a second switch takes seconds.
function Install-Mods([hashtable]$Ids){
  $E=(Get-ChildItem "$WH\Engine" -Directory | Sort-Object { [version]$_.Name } | Select-Object -Last 1).FullName; $MD="$env:ProgramData\Windhawk\Engine\Mods"; $SD="$env:ProgramData\Windhawk\ModsSource"
  $null=New-Item -ItemType Directory "$MD\64","$MD\32",$SD -Force
  $tr=@(@('64','x86_64-w64-mingw32'),@('32','i686-w64-mingw32'))
  foreach($p in $tr){ $c="$WH\Compiler\$($p[1])\bin"; foreach($x in @('libc++.dll','libc++.whl'),@('libunwind.dll','libunwind.whl'),@('windhawk-mod-shim.dll','windhawk-mod-shim.dll')){ if(!(Test-Path "$MD\$($p[0])\$($x[1])")){ Copy-Item "$c\$($x[0])" "$MD\$($p[0])\$($x[1])" } } }
  $jobs=@()
  foreach($id in $Ids.Keys){ $d=$ModDefs.$id; if(!$d){ Write-Output "unknown mod $id"; continue }
    $lib="${id}_$($d.version)_$($d.hash).dll"; Copy-Item "$PSScriptRoot\mods\$id.wh.cpp" "$SD\$id.wh.cpp" -Force
    $t=@(,$tr[0]); if($d.include -contains '*' -and ($d.arch.Count -eq 0 -or $d.arch -contains 'x86')){ $t+=,$tr[1] }
    foreach($tg in $t){ $dst="$MD\$($tg[0])\$lib"; $pre="$PSScriptRoot\modbin\$($tg[0])\$lib"
      if(Test-Path $dst){ continue }
      if((Test-Path $pre) -and (Split-Path $E -Leaf) -eq (Get-Content "$PSScriptRoot\modbin\engine.txt" -EA 0)){ Copy-Item $pre $dst; continue }
      $a=@('-std=c++23','-O2','-shared','-DUNICODE','-D_UNICODE','-DWINVER=0x0A00','-D_WIN32_WINNT=0x0A00','-D_WIN32_IE=0x0A00','-DNTDDI_VERSION=0x0A000008','-D__USE_MINGW_ANSI_STDIO=0','-DWH_MOD',"-DWH_MOD_ID=L\`"$id\`"","-DWH_MOD_VERSION=L\`"$($d.version)\`"","`"$E\$($tg[0])\windhawk.lib`"",'-x','c++',"`"$SD\$id.wh.cpp`"",'-include','windhawk_api.h','-target',$tg[1],'-Wl,--export-all-symbols','-w','-o',"`"$dst.tmp`"")+$d.opts
      while(@($jobs | Where-Object { !$_.p.HasExited }).Count -ge [Environment]::ProcessorCount){ Start-Sleep -Milliseconds 300 }
      $p=Start-Process "$WH\Compiler\bin\clang++.exe" ($a -join ' ') -WorkingDirectory "$WH\Compiler" -PassThru -WindowStyle Hidden -RedirectStandardError "$env:TEMP\$id.$($tg[0]).log"; $null=$p.Handle
      $jobs+=[pscustomobject]@{id=$id;a=$tg[0];p=$p;dst=$dst} } }
  if($jobs){ Say "בונה $($jobs.Count) רכיבים (רק בפעם הראשונה)" }
  foreach($j in $jobs){ $j.p.WaitForExit(); if($j.p.ExitCode -eq 0){ Move-Item "$($j.dst).tmp" $j.dst -Force }else{ Write-Output "BUILD FAILED $($j.id) $($j.a)"; Get-Content "$env:TEMP\$($j.id).$($j.a).log" | Select-Object -First 5 } }
  foreach($id in $Ids.Keys){ $d=$ModDefs.$id; if(!$d){ continue }; $lib="${id}_$($d.version)_$($d.hash).dll"; if(!(Test-Path "$MD\64\$lib")){ continue }
    $k="$MM\$id"; if(Test-Path "$k\Settings"){ Remove-Item "$k\Settings" -Recurse -Force }; Ensure-Key "$k\Settings"
    foreach($p in $d.settings.PSObject.Properties){ Set-ModSetting $id $p.Name $p.Value }
    if($Ids[$id]){ foreach($n in $Ids[$id].Keys){ Set-ModSetting $id $n $Ids[$id][$n] } }
    Set-Reg $k LibraryFileName $lib; foreach($n in 'LoggingEnabled','DebugLoggingEnabled'){ Set-Reg $k $n 0 DWord }
    Set-Reg $k Include ($d.include -join '|'); Set-Reg $k Exclude ($d.exclude -join '|'); Set-Reg $k Architecture ($d.arch -join '|'); Set-Reg $k Version $d.version
    Set-Reg $k SettingsChangeTime ([int](Get-Date -UFormat %s).Split('.')[0]) DWord; Set-Reg $k Disabled 0 DWord } }
function Set-ModSetting($id,$n,$v){ if($v -is [int] -or $v -is [long] -or $v -is [bool]){ Set-Reg "$MM\$id\Settings" $n ([int]$v) DWord }else{ Set-Reg "$MM\$id\Settings" $n ([string]$v) } }
# a plain Restart-Service now and then leaves the engine down, so make sure it is really running
function Restart-Windhawk { foreach($i in 1..4){ Stop-Service Windhawk -Force -EA 0; Start-Sleep 1; Start-Service Windhawk -EA 0; Start-Sleep 1; if((Get-Service Windhawk -EA 0).Status -eq 'Running'){ return } } }
# Explorer must start with the mods already inside it, otherwise it keeps the old icons and buttons until the next restart
function Wait-Mods($Ids){
  $want=@($Ids | Where-Object { $i=$ModDefs.$_.include; ($i -contains 'explorer.exe') -or ($i -contains '*') }); if(!$want){ return $true }
  $sw=[Diagnostics.Stopwatch]::StartNew(); $next=12
  while($sw.Elapsed.TotalSeconds -lt 60){ $p=Get-Process explorer -EA 0 | Sort-Object StartTime | Select-Object -First 1; $have=@($p.Modules | ForEach-Object ModuleName); if(!@($want | Where-Object { $w=$_; !($have | Where-Object { $_ -like "${w}_*" }) })){ return $true }; Start-Sleep 1; if($sw.Elapsed.TotalSeconds -gt $next){ $next+=15; Restart-Windhawk } }
  Write-Output "mods not loaded in explorer: $($want -join ',')"; $false }
function Update-Mod($id){ if(Test-Path "$MM\$id"){ Set-Reg "$MM\$id" SettingsChangeTime ([int](Get-ItemProperty "$MM\$id").SettingsChangeTime+1) DWord } }
function Disable-Mods { foreach($p in $ModDefs.PSObject.Properties){ if(Test-Path "$MM\$($p.Name)"){ Set-Reg "$MM\$($p.Name)" Disabled 1 DWord } } }

# ---------------------------------------------------------------- the user's own look, saved once before the first change
$Keys='HKLM\SOFTWARE\Policies\Microsoft\Windows\System','HKLM\SOFTWARE\Policies\Microsoft\Windows\Personalization','HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\PersonalizationCSP','HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\DefaultColors','HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\notepad.exe',
 'HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Authentication\LogonUI\BootAnimation','HKLM\SOFTWARE\Classes\txtfilelegacy\shell\open\command','HKCU\Control Panel\Colors','HKCU\Control Panel\Cursors','HKCU\Control Panel\Desktop','HKU\.DEFAULT\Control Panel\Colors','HKU\.DEFAULT\Control Panel\Desktop\WindowMetrics','HKCU\AppEvents\Schemes',
 'HKCU\Software\Microsoft\Windows\CurrentVersion\Themes','HKCU\Software\Microsoft\Windows\DWM','HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\Accent','HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\StuckRects3','HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced','HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\HideDesktopIcons','HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\CLSID','HKCU\Software\Microsoft\Windows\CurrentVersion\Search',
 'HKCU\Software\Microsoft\Windows\Shell\Bags\1\Desktop','HKCU\Software\OpenShell','HKCU\Software\Microsoft\Windows\CurrentVersion\App Paths\notepad.exe','HKCU\Software\Microsoft\Notepad'
function Get-Sid { [Security.Principal.WindowsIdentity]::GetCurrent().User.Value }
function Test-SamePicture($a,$b){ Add-Type -AssemblyName System.Drawing; try{ $p=foreach($f in $a,$b){ $i=[Drawing.Image]::FromFile($f); $s=New-Object Drawing.Bitmap $i,12,12; $i.Dispose(); ,@(foreach($x in 0..11){ foreach($y in 0..11){ $s.GetPixel($x,$y) } }); $s.Dispose() }; $d=0; foreach($n in 0..143){ $d+=[math]::Abs($p[0][$n].R-$p[1][$n].R)+[math]::Abs($p[0][$n].G-$p[1][$n].G)+[math]::Abs($p[0][$n].B-$p[1][$n].B) }; ($d/432) -lt 12 }catch{ $false } }
function Save-Baseline {
  if(Test-Path "$Base\baseline.json"){ return }
  Say 'שומר גיבוי של העיצוב הנוכחי שלך'; $null=New-Item -ItemType Directory $Base -Force; $all=$Keys+"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\AccountPicture\Users\$(Get-Sid)"; $list=@()
  for($i=0;$i -lt $all.Count;$i++){ $f="$Base\$i.reg"; cmd /c "reg query `"$($all[$i])`" >nul 2>&1"; $has=$LASTEXITCODE -eq 0
    if($has){ cmd /c "reg export `"$($all[$i])`" `"$f`" /y >nul 2>&1"; if(!(Test-Path $f) -or (Get-Item $f).Length -lt 40){ throw "הגיבוי נכשל: $($all[$i])" } }
    $list+=@{key=$all[$i];had=$has} }
  # custom Windows builds may show another picture than the registered one: keep what is really on screen
  $wp=(Get-ItemProperty 'HKCU:\Control Panel\Desktop').Wallpaper; $tc="$env:APPDATA\Microsoft\Windows\Themes\TranscodedWallpaper"
  if($wp -and (Test-Path -LiteralPath $wp)){ Copy-Item -LiteralPath $wp "$Base\wallpaper$([IO.Path]::GetExtension($wp))" }
  if(Test-Path $tc){ if(!$wp -or !(Test-Path -LiteralPath $wp) -or !(Test-SamePicture $tc $wp)){ Copy-Item $tc "$Base\shown.jpg"; $wp="$Base\shown.jpg" } }
  $tm=Get-ItemProperty HKCU:\Software\Microsoft\Windows\CurrentVersion\ThemeManager; $st="$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup"
  $ttb=Get-Process TranslucentTB -EA 0 | Select-Object -First 1
  $nl=Get-ChildItem 'C:\Program Files*' -Recurse -Depth 2 -Filter shell.exe -EA 0 | Where-Object { $_.FullName -match 'Nilesoft' } | Select-Object -First 1
  Save-Text "$Base\baseline.json" (@{keys=$list;wallpaper=$wp;style=[Environment]::ExpandEnvironmentVariables("$($tm.DllName)");color=$tm.ColorName;size=$tm.SizeName;translucentTB=$ttb.Path;ttbLink=(Test-Path "$st\TranslucentTB.lnk");nilesoft=$nl.FullName;openshell=(Test-Path $OSH);date=(Get-Date -Format s)} | ConvertTo-Json -Depth 5) }

# A few Explorer values are guarded by Windows (reg.exe then reports an error although the rest was written),
# so the key is never dropped first: extra values and subkeys go one by one, then the saved file is merged in.
function Remove-Value($name,$v){ $h,$sub=$name.Split('\',2); $root=@{HKEY_LOCAL_MACHINE=[Microsoft.Win32.Registry]::LocalMachine;HKEY_CURRENT_USER=[Microsoft.Win32.Registry]::CurrentUser;HKEY_USERS=[Microsoft.Win32.Registry]::Users}[$h]; try{ $w=$root.OpenSubKey($sub,$true); $w.DeleteValue($v,$false); $w.Close() }catch{} }
function Restore-Key($key,$file){
  if(!$file){ cmd /c "reg delete `"$key`" /f >nul 2>&1"; return }
  $keep=@{}; $cur=$null; $rx='^"((?:[^"\\]|\\.)*)"='
  foreach($l in [IO.File]::ReadAllLines($file)){ if($l -match '^\[(.+)\]$'){ $cur=$matches[1]; $keep[$cur]=@{} }elseif($cur -and $l -match $rx){ $keep[$cur][($matches[1] -replace '\\(.)','$1')]=1 }elseif($cur -and $l.StartsWith('@=')){ $keep[$cur]['']=1 } }
  $root="Registry::"+($key -replace '^HKLM','HKEY_LOCAL_MACHINE' -replace '^HKCU','HKEY_CURRENT_USER' -replace '^HKU','HKEY_USERS')
  $all=@(Get-Item -LiteralPath $root -EA 0)+@(Get-ChildItem -LiteralPath $root -Recurse -EA 0)
  foreach($k in $all){ if(!$k){ continue }; $n=$k.Name; if(!$keep.ContainsKey($n)){ Remove-Item -LiteralPath "Registry::$n" -Recurse -Force -EA 0; continue }
    foreach($v in $k.GetValueNames()){ if(!$keep[$n].ContainsKey($v)){ [void](Remove-Value $n $v) } } }
  cmd /c "reg import `"$file`" >nul 2>&1" }

# Puts back exactly what the user had. $final: the user asked for the original look, so also restart the helpers we paused.
# Open-Shell's Explorer add-ons start its menu and status bar by themselves, so switching it off needs both of its own settings
# $explorer: also its toolbar and status bar inside Explorer windows, which only the XP look wants
function Set-OpenShellState([bool]$on,[bool]$explorer=$false){ Set-Reg 'HKCU:\Software\OpenShell\StartMenu\Settings' AutoStart ([int]$on) DWord; Set-Reg 'HKCU:\Software\OpenShell\ClassicExplorer\Settings' ShowStatusBar ([int]$explorer) DWord
  foreach($d in @('ClassicExplorer64.dll','System32'),@('ClassicExplorer32.dll','SysWOW64')){ $f="$env:ProgramFiles\Open-Shell\$($d[0])"; if(Test-Path $f){ $a=if($explorer){'/s'}else{'/s /u'}; $q=Start-Process "$env:SystemRoot\$($d[1])\regsvr32.exe" "$a `"$f`"" -PassThru -WindowStyle Hidden; $null=$q.WaitForExit(15000) } } }
# Word, Excel and PowerPoint follow the look: black for dark ones, light for the others. The value the user had is kept and comes back with the original look
$OfficeKey='HKCU:\Software\Microsoft\Office\16.0\Common'; $OfficeOld="$Data\office-theme.txt"
function Set-OfficeLook($dark){ if(!(Test-Path 'HKLM:\SOFTWARE\Microsoft\Office\ClickToRun\Configuration') -and !(Test-Path $OfficeKey)){ return }
  if(!(Test-Path $OfficeOld)){ Set-Content $OfficeOld "$((Get-ItemProperty $OfficeKey -EA 0).'UI Theme')" }; $v= if($dark){ 4 }else{ 0 }; Set-Reg $OfficeKey 'UI Theme' $v DWord
  Get-ChildItem "$OfficeKey\Roaming\Identities\*\Settings\1186\*\PendingChanges" -EA 0 | ForEach-Object { Set-ItemProperty $_.PSPath Data ([byte[]]($v,0,0,0)) -EA 0 } }
function Reset-OfficeLook { if(!(Test-Path $OfficeOld)){ return }; $v="$(Get-Content $OfficeOld -TotalCount 1)".Trim(); if($v -match '^\d+$'){ Set-Reg $OfficeKey 'UI Theme' ([int]$v) DWord }else{ Remove-ItemProperty $OfficeKey 'UI Theme' -EA 0 }; Remove-Item $OfficeOld -Force -EA 0 }
function Reset-Look([bool]$final){
  if($final){ Reset-OfficeLook }
  if(!(Test-Path "$Base\baseline.json")){ return }
  $b=Read-Json "$Base\baseline.json"
  Get-Process ZikitShell,RetroBar,Start8 -EA 0 | Stop-Process -Force; foreach($n in 'ZikitShell','RetroBar','Start8'){ Remove-ItemProperty $Run $n -EA 0 }
  if(Test-Path 'C:\Program Files\AuthXP\LogonUX.orig.txt'){ $now=(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\WindowsRuntime\ActivatableClassId\Windows.Internal.UI.Logon.Controller.LogonUX').DllPath; if($now -match 'AuthXP'){ & 'C:\Program Files\AuthXP\authxp.ps1' -Remove } }
  $cur=[Environment]::ExpandEnvironmentVariables("$((Get-ItemProperty HKCU:\Software\Microsoft\Windows\CurrentVersion\ThemeManager).DllName)")
  $style= if($b.style -and (Test-Path $b.style)){ $b.style }else{ 'C:\Windows\Resources\Themes\aero\aero.msstyles' }
  if($cur -and $cur -ne $style){ $c= if($b.color){ $b.color }else{ 'NormalColor' }; $z= if($b.size){ $b.size }else{ 'NormalSize' }; $null=[WF.N]::SetVisualStyle($style,$c,$z,0); Start-Sleep 2 }
  # painted window buttons live in dwm.exe until it restarts (one short flicker)
  $painted=(Get-ItemProperty "$MM\caption-buttons-customizer" -EA 0).Disabled -eq 0; Disable-Mods; if($painted){ Start-Sleep 2; Get-Process dwm -EA 0 | Stop-Process -Force; Start-Sleep 2 }
  if(Test-Path $OSH){ $null=Start-Process $OSH '-exit' -PassThru -EA 0; Start-Sleep 1; Get-Process StartMenu -EA 0 | Stop-Process -Force; Remove-ItemProperty HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run 'Open-Shell Start Menu' -EA 0 }
  if(Test-Path $OSH){ Set-OpenShellState $false }; Get-Process explorer -EA 0 | Stop-Process -Force
  for($i=0;$i -lt $b.keys.Count;$i++){ $k=$b.keys[$i]; if($k.had -and !(Test-Path "$Base\$i.reg")){ continue }
    Restore-Key $k.key $(if($k.had){"$Base\$i.reg"}) }
  if((Get-ItemProperty HKLM:\SOFTWARE\Policies\Microsoft\Edge -EA 0).BrowserThemeColor -eq '#9EBEF5'){ Remove-ItemProperty HKLM:\SOFTWARE\Policies\Microsoft\Edge BrowserThemeColor }
  # the classic programs belong to the full kits only
  $sm="$env:ProgramData\Microsoft\Windows\Start Menu\Programs"; $ws=New-Object -ComObject WScript.Shell
  foreach($d in 'משחקים','עזרים'){ if(Test-Path "$sm\$d"){ Get-ChildItem "$sm\$d\*.lnk" | Where-Object { $ws.CreateShortcut($_.FullName).TargetPath -match '\\Program Files\\Windows (XP|98|7|8)\\|\\System32\\notepad\.exe$' } | Remove-Item -Force -EA 0; if(!(Get-ChildItem "$sm\$d")){ Remove-Item "$sm\$d" -Force } } }
  if(!$b.openshell){ Remove-Item "$env:APPDATA\OpenShell\Pinned\*.lnk" -Force -EA 0 }
  if((Test-Path $OSH) -and !($final -and $b.openshell)){ Set-OpenShellState $false; Get-Process StartMenu -EA 0 | Stop-Process -Force; Get-Process explorer -EA 0 | Stop-Process -Force }
  $wp= if($b.wallpaper -and (Test-Path $b.wallpaper)){ $b.wallpaper }else{ (Get-ChildItem "$Base\wallpaper.*" -EA 0 | Select-Object -First 1).FullName }
  $null=[WF.N]::SystemParametersInfo(20,0,"$wp",3); $null=[WF.N]::SystemParametersInfo(0x57,0,$null,3)
  if($final){
    if($b.openshell -and (Test-Path $OSH)){ Set-Reg HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run 'Open-Shell Start Menu' "`"$OSH`" -autorun" }
    if($b.nilesoft -and (Test-Path $b.nilesoft)){ $q=Start-Process $b.nilesoft '-register -silent' -PassThru; $null=$q.WaitForExit(8000) }
    $st="$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup"; if($b.ttbLink -and (Test-Path "$Base\TranslucentTB.lnk")){ Copy-Item -LiteralPath "$Base\TranslucentTB.lnk" $st -Force }
    if($b.translucentTB -and (Test-Path $b.translucentTB)){ Start-AsUser $b.translucentTB }
    Restart-Windhawk; Send-Change 'ImmersiveColorSet' } }

# helpers of the custom Windows build that repaint the taskbar or the context menu would fight a theme
function Pause-Helpers { $st="$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup"; if(Test-Path "$st\TranslucentTB.lnk"){ Move-Item -LiteralPath "$st\TranslucentTB.lnk" "$Base\TranslucentTB.lnk" -Force }; Get-Process TranslucentTB -EA 0 | Stop-Process -Force
  $b=Read-Json "$Base\baseline.json"; if($b.nilesoft -and (Test-Path $b.nilesoft)){ $q=Start-Process $b.nilesoft '-unregister -silent' -PassThru; $null=$q.WaitForExit(8000) } }
# the replacement bars switch the real taskbar to auto-hide; give it back in the state the user had
function Show-Taskbar { $on=$false; $f=Get-ChildItem "$Base\*.reg" | Where-Object { Select-String -LiteralPath $_.FullName -SimpleMatch 'StuckRects3]' -Quiet } | Select-Object -First 1; $m=$null; if($f){ $m=Select-String -LiteralPath $f.FullName -Pattern '"Settings"=hex:(?:[0-9a-f]{2},){8}([0-9a-f]{2})' | Select-Object -First 1 }; if($m){ $on=[bool]([Convert]::ToInt32($m.Matches[0].Groups[1].Value,16) -band 1) }
  for($i=0;$i -lt 20 -and [WF.N]::FindWindow('Shell_TrayWnd',$null) -eq [IntPtr]::Zero;$i++){ Start-Sleep -Milliseconds 500 }; Start-Sleep 2; [WF.N]::AutoHide($on) }
function Restart-Explorer { Get-Process explorer -EA 0 | Stop-Process -Force; Start-Sleep 3; if(!(Get-Process explorer -EA 0)){ Start-AsUser 'C:\Windows\explorer.exe' }; Start-Sleep 2 }

# ---------------------------------------------------------------- pieces of a look
function ABGR($hex){ $h=$hex.TrimStart('#'); [int]('0xff'+$h.Substring(4,2)+$h.Substring(2,2)+$h.Substring(0,2)) }
$Cur=@{
 light=@{Arrow='aero_arrow.cur';Help='aero_helpsel.cur';AppStarting='aero_working.ani';Wait='aero_busy.ani';NWPen='aero_pen.cur';No='aero_unavail.cur';SizeNS='aero_ns.cur';SizeWE='aero_ew.cur';SizeNWSE='aero_nwse.cur';SizeNESW='aero_nesw.cur';SizeAll='aero_move.cur';UpArrow='aero_up.cur';Hand='aero_link.cur'}
 black=@{Arrow='arrow_r.cur';Help='help_r.cur';AppStarting='wait_r.cur';Wait='busy_r.cur';Crosshair='cross_r.cur';IBeam='beam_r.cur';NWPen='pen_r.cur';No='no_r.cur';SizeNS='size4_r.cur';SizeWE='size3_r.cur';SizeNWSE='size2_r.cur';SizeNESW='size1_r.cur';SizeAll='move_r.cur';UpArrow='up_r.cur'} }
# one ordinary .theme file sets picture, accent colour, light/dark and pointers the way Windows itself does
function Apply-ThemeFile($t,$wall){
  $c=$t.accent.TrimStart('#').ToUpper(); $m= if($t.dark){'Dark'}else{'Light'}; $sm= if($t.darkShell -or ($t.dark -and $t.darkShell -ne $false)){'Dark'}else{'Light'}
  $q=$Cur[$(if($t.cursor){$t.cursor}else{'light'})]
  $x="[Theme]`r`nDisplayName=$($t.name)`r`nThemeId={$([guid]::NewGuid())}`r`n`r`n[Control Panel\Desktop]`r`nWallpaper=$wall`r`nTileWallpaper=0`r`nWallpaperStyle=10`r`nPattern=`r`n`r`n[VisualStyles]`r`nPath=%SystemRoot%\Resources\Themes\Aero\Aero.msstyles`r`nColorStyle=NormalColor`r`nSize=NormalSize`r`nAutoColorization=0`r`nColorizationColor=0XC4$c`r`nSystemMode=$sm`r`nAppMode=$m`r`nVisualStyleVersion=10`r`n`r`n[MasterThemeSelector]`r`nMTSM=RJSPBS`r`n`r`n[Control Panel\Cursors]`r`nDefaultValue=$($t.name)`r`n"
  foreach($n in $q.Keys){ $x+="$n=%SystemRoot%\cursors\$($q[$n])`r`n" }
  $f="$env:SystemRoot\Resources\Themes\Zikit-$($t.id).theme"; [IO.File]::WriteAllText($f,$x,[Text.Encoding]::Unicode); $want="$wall"
  foreach($i in 1..3){ Start-Process $f; Start-Sleep 5; Get-Process SystemSettings -EA 0 | Stop-Process -Force; if((Get-ItemProperty 'HKCU:\Control Panel\Desktop').Wallpaper -eq $want){ break } }
  if((Get-ItemProperty 'HKCU:\Control Panel\Desktop').Wallpaper -ne $want){ $null=[WF.N]::SystemParametersInfo(20,0,$want,3) } }
function Set-Colors($t){
  Set-Reg $Pers AppsUseLightTheme ([int](!$t.dark)) DWord; Set-Reg $Pers SystemUsesLightTheme ([int](!($t.darkShell -or ($t.dark -and $t.darkShell -ne $false)))) DWord
  Set-Reg $Pers EnableTransparency ([int]($t.transparent -ne $false)) DWord; Set-Reg $Pers ColorPrevalence ([int][bool]$t.accentBar) DWord
  if($t.title){ Set-Reg $Dwm ColorPrevalence 1 DWord; Set-Reg $Dwm AccentColor (ABGR $t.title) DWord; Set-Reg $Dwm AccentColorInactive (ABGR $(if($t.titleOff){$t.titleOff}else{$t.title})) DWord }else{ Set-Reg $Dwm ColorPrevalence 0 DWord } }
function Set-OpenShell($s,$logo){
  $o='HKCU:\Software\OpenShell\StartMenu'; Set-Reg $o ShowedStyle2 1 DWord; $o="$o\Settings"; $sty=$s.style; $sfx=@{Classic1='C1';Classic2='C2';Win7='W7'}[$sty]
  Set-Reg $o MenuStyle $sty; Set-Reg $o "Skin$sfx" $s.skin; Set-Reg $o "SkinVariation$sfx" "$($s.variation)"; if($s.options){ Set-Reg $o "SkinOptions$sfx" ([string[]]$s.options) MultiString }
  foreach($v in @{EnableStartButton=[int][bool]$s.button;ShiftWin=0;HighlightNew=0;CheckWinUpdates=0;SkipMetro=1;RecentMetroApps=0;StartScreenShortcut=0}.GetEnumerator()){ Set-Reg $o $v.Key $v.Value DWord }
  Set-Reg $o RecentPrograms Frequent; Set-Reg $o PinnedPrograms PinnedItems; Set-Reg $o MaxRecentPrograms 8 DWord
  $pd="$env:APPDATA\OpenShell\Pinned"; $null=New-Item -ItemType Directory $pd -Force; $w=New-Object -ComObject WScript.Shell
  foreach($x in @('סייר הקבצים','C:\Windows\explorer.exe'),@('פנקס רשימות','C:\Windows\System32\notepad.exe'),@('מחשבון','C:\Windows\System32\calc.exe'),@('שורת הפקודה','C:\Windows\System32\cmd.exe'),@('הגדרות','C:\Windows\ImmersiveControlPanel\SystemSettings.exe')){ if(!(Test-Path -LiteralPath "$pd\$($x[0]).lnk")){ $l=$w.CreateShortcut("$pd\t.lnk"); $l.TargetPath=$x[1]; $l.Save(); Move-Item -LiteralPath "$pd\t.lnk" "$pd\$($x[0]).lnk" -Force } }
  if($s.button){ Set-Reg $o StartButtonType CustomButton; Set-Reg $o StartButtonPath $logo; Set-Reg $o StartButtonSize $(if($s.buttonSize){$s.buttonSize}else{44}) DWord }
  Set-Reg $o AutoStart 1 DWord; Set-Reg HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run 'Open-Shell Start Menu' "`"$OSH`" -autorun"; Start-AsUser $OSH '-autorun' }
function Set-RetroBar($r){
  Get-Process RetroBar -EA 0 | Stop-Process -Force; $d="$env:LOCALAPPDATA\RetroBar"; $null=New-Item -ItemType Directory $d -Force
  $s=@{Language=$(if((Get-UICulture).Name -like 'he*'){'עברית'}else{'English'});Theme=$r.theme;ShowInputLanguage=$true;ShowQuickLaunch=$false;ShowClock=$true;CollapseNotifyIcons=$true;LockTaskbar=$true;AllowFontSmoothing=[bool]$r.smooth;CheckForUpdates=$false;ShowTaskBadges=$false;TaskbarScale=1.0;Edge=3}
  Save-Text "$d\settings.json" ($s | ConvertTo-Json); Set-Reg $Run RetroBar "`"$RB`""; Start-AsUser $RB }
function Set-LockImage($img){ $pc='HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\PersonalizationCSP'; foreach($n in 'LockScreenImagePath','LockScreenImageUrl'){ Set-Reg $pc $n $img }; Set-Reg $pc LockScreenImageStatus 1 DWord }
function To-Hash($o){ $h=@{}; if($o){ foreach($p in $o.PSObject.Properties){ $h[$p.Name]=$p.Value } }; $h }
