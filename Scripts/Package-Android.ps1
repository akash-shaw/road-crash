<#
Makes an APK in Saved/Builds/<Name>. Never writes into a folder that already holds one.
  .\Scripts\Package-Android.ps1 -Name my-build                  Development, for tests and measurements
  .\Scripts\Package-Android.ps1 -Name my-ship -Shipping         Shipping, but marked as debuggable and with the test signature
  -Unlocked   the edition in which everything is open, as com.akashshaw.roadcrash.unlocked
  -TestCopy   another package name, so that it is installed beside the game and never touches the player's saved game
  -Release    Shipping, not debuggable, with a signature that is thrown away. For Build-Release.ps1, which signs it properly
#>
param([Parameter(Mandatory)][string]$Name, [switch]$Shipping, [switch]$Unlocked, [switch]$TestCopy, [switch]$Release)
if ($Unlocked -and $TestCopy) { Write-Error 'A test copy of the Unlocked edition is not needed: it has a package name of its own.'; exit 1 }
$Root = Split-Path $PSScriptRoot
Set-Location $Root
$Out = Join-Path $Root "Saved\Builds\$Name"
$Log = Join-Path $Root "Saved\pack-$Name.log"
if (Get-ChildItem $Out -Recurse -Filter *.apk -ErrorAction SilentlyContinue) { Write-Error "$Out holds an APK already."; exit 1 }
& "$PSScriptRoot\Set-BuildEnv.ps1" | Out-Null   # not with a dot: its variables would replace the ones here
& "$PSScriptRoot\Test-MachineReady.ps1" -For Package
if ($LASTEXITCODE -ne 0) { Write-Error 'The computer is not ready. Nothing was built.'; exit 1 }

# Unreal's custom configurations do not reach the Android packaging step, so these files are changed for the time of the build.
# In the repository they always describe the Standard edition. Copies of them lie here until they are back in place.
$Files = 'Config\DefaultEngine.ini', 'Build\Android\res\drawable-nodpi\icon_ground.png'
$Kept = Join-Path $Root 'Saved\BeforePackaging'
$Key = Join-Path $Root 'Build\Android\thrown-away.keystore'
function Restore-Project
{
    foreach ($File in $Files)
    {
        $Copy = Join-Path $Kept (Split-Path $File -Leaf)
        if (Test-Path $Copy) { Copy-Item $Copy (Join-Path $Root $File) -Force; Remove-Item $Copy }
    }
    if (Test-Path $Key) { Remove-Item $Key }
}
$Kind = if ($Shipping -or $Release) { 'Shipping' } else { 'Development' }
$Start = Get-Date
$Result = 1
Restore-Project   # in case an earlier build was stopped in the middle
try
{
    New-Item -ItemType Directory -Force $Kept | Out-Null
    foreach ($File in $Files) { Copy-Item (Join-Path $Root $File) (Join-Path $Kept (Split-Path $File -Leaf)) }

    $Config = Join-Path $Root $Files[0]
    $Text = [IO.File]::ReadAllText($Config)
    $Id, $Title = if ($Unlocked) { 'com.akashshaw.roadcrash.unlocked', 'ROAD CRASH Unlocked' } elseif ($TestCopy) { 'com.akashshaw.roadcrash.test', 'RC Test' } else { 'com.akashshaw.roadcrash', 'ROAD CRASH' }
    $Lines = "PackageName=$Id`nApplicationDisplayName=$Title"
    $More = @()
    if ($Release)
    {
        # Unreal only makes a build that is not debuggable if it may sign it itself, and wants the password in this file. The
        # permanent key must never come near the project, so this one is made for a few minutes and belongs to nobody.
        $Password = [guid]::NewGuid().ToString('N')
        & "$env:JAVA_HOME\bin\keytool.exe" -genkeypair -keystore $Key -storetype PKCS12 -alias throwaway -keyalg RSA -keysize 2048 -validity 2 -storepass $Password -keypass $Password -dname 'CN=Thrown away' 2>$null
        $Lines += "`nKeyStore=thrown-away.keystore`nKeyAlias=throwaway`nKeyStorePassword=$Password`nKeyPassword=$Password"
        $More += '-distribution'
    }
    $New = [regex]::Replace($Text, '(?m)^PackageName=com\.akashshaw\.roadcrash\r?\nApplicationDisplayName=ROAD CRASH(?=\r?$)', $Lines)
    if ($New -eq $Text -and ($Unlocked -or $TestCopy -or $Release)) { throw 'The package name was not found in Config\DefaultEngine.ini.' }
    [IO.File]::WriteAllText($Config, $New, (New-Object Text.UTF8Encoding $false))
    if ($Unlocked)
    {
        Copy-Item (Join-Path $Root 'Build\Editions\Unlocked\res\drawable-nodpi\icon_ground.png') (Join-Path $Root $Files[1]) -Force
        $More += '-ubtargs=-ProjectDefine:ROADCRASH_UNLOCKED=1'
    }
    & "$env:UE_ROOT\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun "-project=$Root\RoadCrash.uproject" -platform=Android -cookflavor=Multi "-clientconfig=$Kind" `
        -build -cook -stage -pak -package -archive "-archivedirectory=$Out" -unattended -nop4 -utf8output $More *> $Log
    $Result = $LASTEXITCODE
}
finally { Restore-Project }
"exit $Result after $([int]((Get-Date) - $Start).TotalSeconds) s, log: $Log"
Get-ChildItem $Out -Recurse -Filter *.apk -ErrorAction SilentlyContinue | ForEach-Object { "$($_.FullName)  $([math]::Round($_.Length / 1MB, 1)) MB" }
exit $Result
