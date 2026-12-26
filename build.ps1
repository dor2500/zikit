# Builds dist\Zikit. The three helper programs come from their own projects' release pages and are checked against fixed hashes.
$ErrorActionPreference='Stop'; Set-Location $PSScriptRoot; $bin="$PSScriptRoot\engine\bin"; $null=New-Item -ItemType Directory $bin -Force
foreach($x in @('windhawk_setup.exe','https://github.com/ramensoftware/windhawk/releases/download/v1.7.3/windhawk_setup.exe','5116cc1703384aac88b8d7a3b57f172aea5da32b6df7355fb2f8247d23813c8f'),@('OpenShellSetup_4_4_198.exe','https://github.com/Open-Shell/Open-Shell-Menu/releases/download/v4.4.198/OpenShellSetup_4_4_198.exe','a4d2d4459de55b5e962ba2a14f7bb794170511649138173dfa72949837b48c3f'),@('RetroBar.Portable.zip','https://github.com/dremin/RetroBar/releases/download/v1.22.122/RetroBar.Portable.zip','6ab0d0972535e5efedc13c83403b52883edb06881d2d6aa18bf8af379bc7a128')){
  $f="$bin\$($x[0])"; if(!(Test-Path $f)){ & curl.exe -sSL --fail --retry 3 -o $f $x[1] }; if((Get-FileHash $f).Hash -ne $x[2]){ Remove-Item $f; throw "$($x[0]) is not the expected file" } }
foreach($s in 'texts','moddefs','themes'){ python build\$s.py; if($LASTEXITCODE){ throw $s } }
dotnet build shell -c Release -v q -nologo; if($LASTEXITCODE){ throw 'shell' }; Copy-Item shell\bin\Release\net48\ZikitShell.exe $bin -Force
dotnet build gui -c Release -v q -nologo; if($LASTEXITCODE){ throw 'gui' }
$d='dist\Zikit'; if(Test-Path $d){ Remove-Item $d -Recurse -Force }; $null=New-Item -ItemType Directory $d; Copy-Item gui\bin\Release\net48\Zikit.exe,LICENSE,THIRD-PARTY.txt $d; Copy-Item engine $d -Recurse
Compress-Archive $d dist\Zikit.zip -Force; Get-Item dist\Zikit.zip | Select-Object Name,Length
