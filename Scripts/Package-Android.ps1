<#
Makes an APK in Saved/Builds/<Name>. Never writes into a folder that already holds one.
  .\Scripts\Package-Android.ps1 -Name my-build                  Development, for tests and measurements
  .\Scripts\Package-Android.ps1 -Name my-ship -Shipping         Shipping, what players would get, but with the test signature
  -TestCopy   another package name, so that it is installed beside the game and never touches the player's saved game
#>
param([Parameter(Mandatory)][string]$Name, [switch]$Shipping, [switch]$TestCopy)
$Root = Split-Path $PSScriptRoot
Set-Location $Root
$Out = Join-Path $Root "Saved\Builds\$Name"
$Log = Join-Path $Root "Saved\pack-$Name.log"
if (Get-ChildItem $Out -Recurse -Filter *.apk -ErrorAction SilentlyContinue) { Write-Error "$Out holds an APK already."; exit 1 }
. "$PSScriptRoot\Set-BuildEnv.ps1" | Out-Null
& "$PSScriptRoot\Test-MachineReady.ps1" -For Package
if ($LASTEXITCODE -ne 0) { Write-Error 'The computer is not ready. Nothing was built.'; exit 1 }

# Unreal's custom configurations do not reach the Android packaging step, so two lines are changed for the time of the build.
$Config = Join-Path $Root 'Config\DefaultEngine.ini'
$Lines = @(@('PackageName=com.akashshaw.roadcrash', 'PackageName=com.akashshaw.roadcrash.test'), @('ApplicationDisplayName=ROAD CRASH', 'ApplicationDisplayName=RC Test'))
function Switch-Name([int]$From, [int]$To)
{
    $Text = [IO.File]::ReadAllText($Config)
    foreach ($Pair in $Lines) { $Text = [regex]::Replace($Text, '(?m)^' + [regex]::Escape($Pair[$From]) + '(?=\r?$)', $Pair[$To]) }
    [IO.File]::WriteAllText($Config, $Text, (New-Object Text.UTF8Encoding $false))
}
$Kind = if ($Shipping) { 'Shipping' } else { 'Development' }
$Start = Get-Date
$Result = 1
try
{
    Switch-Name 1 0   # in case an earlier build was stopped in the middle
    if ($TestCopy) { Switch-Name 0 1 }
    & "$env:UE_ROOT\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun "-project=$Root\RoadCrash.uproject" -platform=Android -cookflavor=Multi "-clientconfig=$Kind" `
        -build -cook -stage -pak -package -archive "-archivedirectory=$Out" -unattended -nop4 -utf8output *> $Log
    $Result = $LASTEXITCODE
}
finally { if ($TestCopy) { Switch-Name 1 0 } }
"exit $Result after $([int]((Get-Date) - $Start).TotalSeconds) s, log: $Log"
Get-ChildItem $Out -Recurse -Filter *.apk -ErrorAction SilentlyContinue | ForEach-Object { "$($_.FullName)  $([math]::Round($_.Length / 1MB, 1)) MB" }
exit $Result
