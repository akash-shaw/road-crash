<#
.SYNOPSIS
    Prepares this PowerShell session for ROAD CRASH command-line builds.

.DESCRIPTION
    Finds Unreal Engine, the Android SDK and NDK, and Android Studio's Java, checks the versions
    this engine needs, then sets environment variables for this session and programs it starts.
    Nothing is written to the user or machine environment, and nothing is installed.

    Each path is taken from the first source that has it:
      1. a script parameter
      2. Scripts/BuildEnv.local.json (git-ignored), with any of these keys:
         { "EngineRoot": "", "AndroidSdk": "", "AndroidNdk": "", "JavaHome": "" }
      3. automatic detection
    An existing JAVA_HOME is ignored on purpose: it may point to a Java version Unreal cannot use.

.EXAMPLE
    .\Scripts\Set-BuildEnv.ps1
    & "$env:UE_ROOT\Engine\Build\BatchFiles\RunUAT.bat" Turnkey -command=VerifySdk -platform=Android

.EXAMPLE
    .\Scripts\Set-BuildEnv.ps1 -CheckOnly
#>
[CmdletBinding()]
param(
    [string]$EngineRoot,
    [string]$AndroidSdk,
    [string]$AndroidNdk,
    [string]$JavaHome,
    # Report problems without changing the session
    [switch]$CheckOnly
)

$ErrorActionPreference = 'Stop'
$requiredJava = 21
$projectRoot = Split-Path $PSScriptRoot -Parent
$problems = New-Object System.Collections.Generic.List[string]

function Get-RegistryValue([string]$Path, [string]$Name) {
    $item = Get-ItemProperty -Path $Path -ErrorAction SilentlyContinue
    if ($item -and $item.PSObject.Properties[$Name]) { $item.$Name }
}

function Select-ExistingPath([string[]]$Candidates) {
    foreach ($candidate in $Candidates) {
        if ($candidate -and (Test-Path -LiteralPath $candidate -PathType Container)) {
            return (Resolve-Path -LiteralPath $candidate).ProviderPath.TrimEnd('\')
        }
    }
}

# An explicit path that is wrong is an error, never a reason to fall back to detection.
function Resolve-ToolPath([string]$Label, [string]$Explicit, [string[]]$Detected) {
    if ($Explicit) {
        $found = Select-ExistingPath @($Explicit)
        if (-not $found) { $problems.Add("$Label was set to '$Explicit', which does not exist.") }
        return $found
    }
    Select-ExistingPath $Detected
}

# --- Overrides -------------------------------------------------------------
$localFile = Join-Path $PSScriptRoot 'BuildEnv.local.json'
if (Test-Path -LiteralPath $localFile) {
    try { $local = Get-Content -LiteralPath $localFile -Raw | ConvertFrom-Json }
    catch { throw "Scripts/BuildEnv.local.json is not valid JSON (use \\ or / in paths): $($_.Exception.Message)" }
    foreach ($key in 'EngineRoot', 'AndroidSdk', 'AndroidNdk', 'JavaHome') {
        if (-not (Get-Variable $key -ValueOnly) -and $local.PSObject.Properties[$key]) {
            Set-Variable $key $local.$key
        }
    }
}

# --- Unreal Engine ---------------------------------------------------------
$uproject = Get-ChildItem -LiteralPath $projectRoot -Filter *.uproject | Select-Object -First 1
$association = (Get-Content -LiteralPath $uproject.FullName -Raw | ConvertFrom-Json).EngineAssociation
$engine = Resolve-ToolPath 'EngineRoot' $EngineRoot @(
    (Get-RegistryValue 'HKCU:\SOFTWARE\Epic Games\Unreal Engine\Builds' $association),
    (Get-RegistryValue "HKLM:\SOFTWARE\EpicGames\Unreal Engine\$association" 'InstalledDirectory')
)
$sdkInfo = $null
if ($engine) {
    $sdkInfoFile = Join-Path $engine 'Engine\Config\Android\Android_SDK.json'
    if (Test-Path -LiteralPath $sdkInfoFile) {
        $sdkInfo = Get-Content -LiteralPath $sdkInfoFile -Raw | ConvertFrom-Json
    } else {
        $problems.Add("'$engine' has no Android support ($sdkInfoFile is missing). Add Android to the engine installation or correct EngineRoot.")
    }
} elseif (-not $EngineRoot) {
    $problems.Add("Unreal Engine $association was not found. Install it or set EngineRoot.")
}

# --- Android SDK, NDK and packages (versions come from the engine) ----------
$studioKey = 'HKLM:\SOFTWARE\Android Studio'
$sdk = Resolve-ToolPath 'AndroidSdk' $AndroidSdk @(
    $env:ANDROID_HOME,
    (Get-RegistryValue $studioKey 'SdkPath'),
    (Join-Path $env:LOCALAPPDATA 'Android\Sdk')
)
$ndk = $null
if ($sdk -and $sdkInfo) {
    $packages = [ordered]@{
        "platforms;$($sdkInfo.platforms)"         = "platforms\$($sdkInfo.platforms)\android.jar"
        "build-tools;$($sdkInfo.'build-tools')"   = "build-tools\$($sdkInfo.'build-tools')\aapt2.exe"
        "cmake;$($sdkInfo.cmake)"                 = "cmake\$($sdkInfo.cmake)\bin\cmake.exe"
        'platform-tools'                          = 'platform-tools\adb.exe'
    }
    foreach ($package in $packages.Keys) {
        if (-not (Test-Path -LiteralPath (Join-Path $sdk $packages[$package]))) {
            $problems.Add("Android SDK package '$package' is missing from '$sdk'. Install it in Android Studio > SDK Manager.")
        }
    }
    if (-not (Test-Path -LiteralPath (Join-Path $sdk 'licenses\android-sdk-license'))) {
        $problems.Add("Android SDK licences are not accepted in '$sdk'. Accept them in Android Studio > SDK Manager.")
    }

    $ndk = Resolve-ToolPath 'AndroidNdk' $AndroidNdk @((Join-Path $sdk "ndk\$($sdkInfo.ndk)"))
    if ($ndk) {
        $properties = Join-Path $ndk 'source.properties'
        $revision = if (Test-Path -LiteralPath $properties) {
            (Select-String -LiteralPath $properties -Pattern '^Pkg\.Revision\s*=\s*(\S+)').Matches.Groups[1].Value
        }
        if ($revision -ne $sdkInfo.ndk) {
            $problems.Add("The NDK at '$ndk' is version '$revision'. This project needs $($sdkInfo.ndk).")
        }
    } elseif (-not $AndroidNdk) {
        $problems.Add("NDK $($sdkInfo.ndk) is missing. Install 'NDK (Side by side)' $($sdkInfo.ndk) in Android Studio > SDK Manager > SDK Tools.")
    }
} elseif (-not $sdk -and -not $AndroidSdk) {
    $problems.Add('The Android SDK was not found. Install it with Android Studio or set AndroidSdk.')
}

# --- Java --------------------------------------------------------------------
$studio = Get-RegistryValue $studioKey 'Path'
$java = Resolve-ToolPath 'JavaHome' $JavaHome @(
    $(if ($studio) { Join-Path $studio 'jbr' }),
    (Join-Path $env:ProgramFiles 'Android\Android Studio\jbr')
)
$javaVersion = $null
if ($java) {
    $release = Join-Path $java 'release'
    if ((Test-Path -LiteralPath $release) -and ((Get-Content -LiteralPath $release -Raw) -match 'JAVA_VERSION="([^"]+)"')) {
        $javaVersion = $Matches[1]
    }
    if (-not (Test-Path -LiteralPath (Join-Path $java 'bin\javac.exe'))) {
        $problems.Add("'$java' is not a full JDK (bin\javac.exe is missing).")
    } elseif (-not $javaVersion -or $javaVersion.Split('.')[0] -ne "$requiredJava") {
        $problems.Add("Java at '$java' is version '$javaVersion'. Unreal builds need Java $requiredJava.")
    }
} elseif (-not $JavaHome) {
    $problems.Add("Android Studio's Java was not found. Install Android Studio or set JavaHome to a Java $requiredJava JDK.")
}

# --- Result ------------------------------------------------------------------
if ($problems.Count) {
    throw ("Build environment is not ready; nothing was changed:`n  - " + ($problems -join "`n  - ") +
        "`nPaths can be set with parameters or in Scripts/BuildEnv.local.json.")
}

if (-not $CheckOnly) {
    $env:UE_ROOT = $engine
    $env:ANDROID_HOME = $sdk
    $env:ANDROID_SDK_ROOT = $sdk
    $env:NDKROOT = $ndk
    $env:NDK_ROOT = $ndk
    $env:JAVA_HOME = $java
    $first = @((Join-Path $java 'bin'), (Join-Path $sdk 'platform-tools'))
    $rest = $env:Path -split ';' | Where-Object { $_ -and $first -notcontains $_.TrimEnd('\') }
    $env:Path = ($first + $rest) -join ';'
}

[pscustomobject]@{
    Unreal     = $engine
    AndroidSdk = $sdk
    Ndk        = "$ndk ($($sdkInfo.ndk))"
    Java       = "$java ($javaVersion)"
    Applied    = -not $CheckOnly
}
