<#
Builds, signs and checks the two editions for release, one after the other.
  .\Scripts\Build-Release.ps1                       both editions, into Saved\Builds\FinalRelease\v<version>
  .\Scripts\Build-Release.ps1 -Edition Unlocked     only this one
  .\Scripts\Build-Release.ps1 -CheckOnly            checks the APKs that are there
The version comes from Config\DefaultEngine.ini. The key comes from New-SigningKey.ps1 and stays outside the project.
It never replaces an APK, and it refuses to build files that are not committed, so that every APK belongs to a commit.
#>
param([ValidateSet('Both', 'Standard', 'Unlocked')][string]$Edition = 'Both', [switch]$CheckOnly)
$Root = Split-Path $PSScriptRoot
Set-Location $Root
$Version = [regex]::Match([IO.File]::ReadAllText("$Root\Config\DefaultEngine.ini"), '(?m)^VersionDisplayName=(\S+)').Groups[1].Value
$Out = Join-Path $Root "Saved\Builds\FinalRelease\v$Version"
$Editions = if ($Edition -eq 'Both') { 'Standard', 'Unlocked' } else { , $Edition }
& "$PSScriptRoot\Set-BuildEnv.ps1" | Out-Null   # not with a dot: its variables would replace the ones here
$Tools = Get-ChildItem "$env:ANDROID_HOME\build-tools" -Directory | Sort-Object { [version]$_.Name } | Select-Object -Last 1 -ExpandProperty FullName

if (-not $CheckOnly)
{
    if (git status --porcelain --untracked-files=normal) { Write-Error 'There are changes that are not committed.'; exit 1 }
    $Commit = git rev-parse HEAD
    $Signing = if ($env:ROADCRASH_SIGNING) { $env:ROADCRASH_SIGNING } else { Join-Path $env:USERPROFILE 'RoadCrash-Signing' }
    if (-not (Test-Path "$Signing\release.keystore") -or -not (Test-Path "$Signing\password.dpapi")) { Write-Error 'There is no signing key. See Docs\RELEASE.md.'; exit 1 }
    New-Item -ItemType Directory -Force $Out | Out-Null
    foreach ($One in $Editions)
    {
        $Apk = Join-Path $Out "ROAD-CRASH-v$Version-$One-arm64.apk"
        if (Test-Path $Apk) { Write-Error "$Apk exists already."; exit 1 }
        $Name = "release-$Version-$($One.ToLower())-$($Commit.Substring(0, 7))"
        if (-not (Get-ChildItem "Saved\Builds\$Name" -Recurse -Filter *.apk -ErrorAction SilentlyContinue))
        {
            & "$PSScriptRoot\Package-Android.ps1" -Name $Name -Release -Unlocked:($One -eq 'Unlocked')
            if ($LASTEXITCODE -ne 0) { Write-Error "The $One edition was not built."; exit 1 }
        }
        $Built = Get-ChildItem "Saved\Builds\$Name" -Recurse -Filter *.apk | Select-Object -First 1 -ExpandProperty FullName
        $Secret = Get-Content "$Signing\password.dpapi" | ConvertTo-SecureString
        $env:ROADCRASH_KEY_PASSWORD = (New-Object Net.NetworkCredential '', $Secret).Password
        try { & "$Tools\apksigner.bat" sign --ks "$Signing\release.keystore" --ks-key-alias roadcrash --ks-pass env:ROADCRASH_KEY_PASSWORD --v4-signing-enabled false --out $Apk $Built }
        finally { Remove-Item Env:ROADCRASH_KEY_PASSWORD }
        if ($LASTEXITCODE -ne 0) { Write-Error 'It could not be signed.'; exit 1 }
    }
    Set-Content (Join-Path $Out 'source-commit.txt') $Commit -Encoding ascii
}
python "$PSScriptRoot\check_apk.py" --version $Version --tools $Tools $Out $Editions
exit $LASTEXITCODE
