<#
.SYNOPSIS
Checks whether this computer has room for a heavy task. Changes nothing.

.PARAMETER For
Compile (C++), Package (Android cook and APK), Render (Blender), Editor (start Unreal) or Import (large imports).

.EXAMPLE
.\Scripts\Test-MachineReady.ps1 -For Package

Exit code 0: go ahead. Exit code 1: wait or free something first.
#>
param([ValidateSet('Compile', 'Package', 'Render', 'Editor', 'Import')][string]$For = 'Compile')

# Provisional minimums in GB for a 16 GB / 4 GB VRAM computer. Adjust them once real runs have been measured.
$need = @{
    Compile = @{ Ram = 4; Vram = 0;   Disk = 20 }
    Package = @{ Ram = 5.5; Vram = 0; Disk = 40 }   # lowered from 7 with the owner's approval on 2026-12-25; two builds had worked from 6.5 to 6.8
    Render  = @{ Ram = 4; Vram = 2.5; Disk = 5 }
    Editor  = @{ Ram = 5; Vram = 1.5; Disk = 10 }
    Import  = @{ Ram = 3; Vram = 1;   Disk = 10 }
}[$For]

$root = Split-Path $PSScriptRoot -Parent
$ram = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB
$disk = (Get-Item $root).PSDrive.Free / 1GB
$vram = $null
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
    $value = & nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | Select-Object -First 1
    if ("$value" -match '^\s*\d+') { $vram = [double]"$value" / 1024 }
}

$problems = @()
if ($ram -lt $need.Ram) { $problems += 'RAM' }
if ($disk -lt $need.Disk) { $problems += 'disk space' }
if ($null -ne $vram -and $vram -lt $need.Vram) { $problems += 'video memory' }

$vramText = if ($null -eq $vram) { 'unknown' } else { '{0:n1} GB' -f $vram }
'Free: RAM {0:n1} GB (need {1}), video memory {2} (need {3}), disk {4:n0} GB (need {5})' -f $ram, $need.Ram, $vramText, $need.Vram, $disk, $need.Disk

$names = 'UnrealEditor', 'UnrealEditor-Cmd', 'ShaderCompileWorker', 'cl', 'link', 'clang++', 'blender'
$running = Get-Process -Name $names -ErrorAction SilentlyContinue | Group-Object ProcessName
foreach ($group in $running) {
    'Running: {0} x{1}, {2:n1} GB' -f $group.Name, $group.Count, (($group.Group | Measure-Object WorkingSet64 -Sum).Sum / 1GB)
}
# Unreal's build tools run inside dotnet, and Gradle inside java. An idle Gradle daemon does not count.
$tools = @(Get-CimInstance Win32_Process -Filter "Name='dotnet.exe' OR Name='java.exe'" |
    Where-Object { $_.CommandLine -match 'UnrealBuildTool|AutomationTool|GradleWrapperMain' })
$busy = @($running | Where-Object { $_.Name -in 'UnrealEditor-Cmd', 'ShaderCompileWorker', 'cl', 'link', 'clang++' })
if ($tools.Count -or $busy.Count) { $problems += 'another build or cook is running' }

if ($problems.Count) { "NOT READY for ${For}: " + ($problems -join ', '); exit 1 }
"READY for $For"
exit 0
