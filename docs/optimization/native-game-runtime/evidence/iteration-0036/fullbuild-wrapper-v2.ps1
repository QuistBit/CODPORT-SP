param([string]$TaskRepo,[string]$TaskBuild,[string]$TaskToolchain)
$ErrorActionPreference='Stop'
Set-StrictMode -Version 2
# Use this Windows PowerShell host's module, not inherited pwsh PSModulePath.
$utilityManifest=[IO.Path]::Combine($PSHOME,'Modules','Microsoft.PowerShell.Utility','Microsoft.PowerShell.Utility.psd1')
if(-not [IO.File]::Exists($utilityManifest)){throw "Missing host Utility manifest $utilityManifest"}
Import-Module -Name $utilityManifest -ErrorAction Stop
$hashCommand=Get-Command -Name Get-FileHash -ErrorAction Stop
if($hashCommand.ModuleName -cne 'Microsoft.PowerShell.Utility'){throw 'Unexpected Get-FileHash module'}
. (Join-Path $TaskRepo 'tools/build_windows.ps1')
Initialize-MsvcEnvironment
function Capture-E38Tools {
 $rows=@()
 foreach($tool in @('cl.exe','link.exe','lib.exe')) {
  $command=Get-Command -Name $tool -CommandType Application | Select-Object -First 1
  if(-not $command){throw "Missing compiler tool $tool"}
  $p=$command.Source;$f=Get-Item -LiteralPath $p
  $rows+=[ordered]@{name=$tool;path=$p;bytes=$f.Length;sha256=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant();file_version=$f.VersionInfo.FileVersion}
 }
 return ,$rows
}
$before=Capture-E38Tools
$envWitness=@{}
foreach($name in @('INCLUDE','LIB','LIBPATH','VSCMD_ARG_TGT_ARCH','VSCMD_VER','VCToolsInstallDir','WindowsSdkDir','WindowsSDKVersion')) {
 $envWitness[$name]=[Environment]::GetEnvironmentVariable($name)
}
$utilityHost=[ordered]@{PSHOME=$PSHOME;PSEdition=$PSVersionTable.PSEdition;PSVersion=$PSVersionTable.PSVersion.ToString();manifest_path=$utilityManifest;manifest_sha256=(Get-FileHash -LiteralPath $utilityManifest -Algorithm SHA256).Hash.ToLowerInvariant();command_module_path=$hashCommand.Module.Path;command_module_version=$hashCommand.Module.Version.ToString()}
$receipt=@{status='running';tools_before=$before;environment=$envWitness;utility_host=$utilityHost;recipe='Unmodified Invoke-WindowsBuild from pinned tools/build_windows.ps1'}
$exitCode=0
try {
 Invoke-WindowsBuild -Root $TaskRepo -Build $TaskBuild
 $after=Capture-E38Tools
 if(($before|ConvertTo-Json -Depth 6 -Compress)-cne($after|ConvertTo-Json -Depth 6 -Compress)){throw 'Tool binaries changed during compilation'}
 $receipt['tools_after']=$after;$receipt['status']='passed'
} catch {
 $receipt['status']='failed';$receipt['error']=$_.Exception.Message;$exitCode=1
} finally {
 [IO.File]::WriteAllText($TaskToolchain,($receipt|ConvertTo-Json -Depth 8),(New-Object Text.UTF8Encoding($false)))
}
exit $exitCode
