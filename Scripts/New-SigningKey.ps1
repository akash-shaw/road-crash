<#
Makes the permanent signing key of ROAD CRASH, once. Never replaces one. Needs no answers and prints no secret.
  .\Scripts\New-SigningKey.ps1
It goes into a folder of its own outside the repository, which only this Windows user can open:
  RoadCrash-Signing\release.keystore      the key
  RoadCrash-Signing\password.dpapi        its password, readable only by this Windows user on this computer
  RoadCrash-Signing\Backup\               the key and the password as plain text, to be copied to a safe place elsewhere
ROADCRASH_SIGNING can name another folder.
#>
$ErrorActionPreference = 'Stop'
$Folder = if ($env:ROADCRASH_SIGNING) { $env:ROADCRASH_SIGNING } else { Join-Path $env:USERPROFILE 'RoadCrash-Signing' }
$Key = Join-Path $Folder 'release.keystore'
if (Test-Path $Key) { "There is a key already: $Key"; exit 0 }
& "$PSScriptRoot\Set-BuildEnv.ps1" | Out-Null   # not with a dot: its variables would replace the ones here
$Backup = Join-Path $Folder 'Backup'
New-Item -ItemType Directory -Force $Backup | Out-Null
& icacls $Folder /inheritance:r /grant:r "$($env:USERNAME):(OI)(CI)F" | Out-Null

$Bytes = New-Object byte[] 30
$Random = [Security.Cryptography.RandomNumberGenerator]::Create()
$Random.GetBytes($Bytes)
$Password = [Convert]::ToBase64String($Bytes).Replace('+', 'a').Replace('/', 'b')
$env:ROADCRASH_KEY_PASSWORD = $Password      # so that it never stands in a command line
try
{
    $ErrorActionPreference = 'Continue'
    & "$env:JAVA_HOME\bin\keytool.exe" -genkeypair -keystore $Key -storetype PKCS12 -alias roadcrash -keyalg RSA -keysize 4096 -sigalg SHA256withRSA -validity 18250 `
        -storepass:env ROADCRASH_KEY_PASSWORD -keypass:env ROADCRASH_KEY_PASSWORD -dname 'CN=ROAD CRASH' 2>$null
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path $Key)) { Write-Error 'keytool could not make the key.'; exit 1 }
}
finally { Remove-Item Env:ROADCRASH_KEY_PASSWORD }
ConvertTo-SecureString $Password -AsPlainText -Force | ConvertFrom-SecureString | Set-Content (Join-Path $Folder 'password.dpapi') -Encoding ascii
Copy-Item $Key $Backup
@"
ROAD CRASH: signing key

Every version of the game must be signed with this key. If the key or its password is lost, no later version can be
installed over an earlier one, and players would lose their progress. If somebody else gets both, they can publish a
version that phones accept as yours.

Copy this folder (Backup) to a safe place that is not this computer, for example a USB stick or a password manager.

Key:       release.keystore (PKCS12, RSA 4096)
Alias:     roadcrash
Password:  $Password

To use it on another computer: put release.keystore into a folder RoadCrash-Signing in your user folder, and in PowerShell
run this there, with the password from above:
  ConvertTo-SecureString 'PASSWORD' -AsPlainText -Force | ConvertFrom-SecureString | Set-Content password.dpapi -Encoding ascii
"@ | Set-Content (Join-Path $Backup 'READ-ME-FIRST.txt') -Encoding utf8
"The key is in $Folder. Copy its folder Backup to a safe place that is not this computer."
