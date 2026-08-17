param(
    [string]$PrismRoot = "C:\Program Files\Prism2",
    [string]$GuerillaRoot = "C:\Program Files\Guerilla Render",
    [string]$PrismPluginRoot = "$env:USERPROFILE\Documents\Prism2\plugins"
)

$ErrorActionPreference = "Stop"

function Get-FullPath {
    param([string]$Path)

    if (Test-Path -LiteralPath $Path) {
        return (Resolve-Path -LiteralPath $Path).Path
    }

    return [System.IO.Path]::GetFullPath($Path)
}

function Backup-File {
    param(
        [string]$Source,
        [string]$BackupRoot
    )

    if (-not (Test-Path -LiteralPath $Source)) {
        return
    }

    $backupPath = Join-Path $BackupRoot ([System.IO.Path]::GetFileName($Source))
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $backupPath) | Out-Null
    Copy-Item -LiteralPath $Source -Destination $backupPath -Force
}

function Install-File {
    param(
        [string]$Source,
        [string]$Target,
        [string]$BackupRoot
    )

    if (-not (Test-Path -LiteralPath $Source)) {
        throw "Missing package file: $Source"
    }

    Backup-File -Source $Target -BackupRoot $BackupRoot
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $Target) | Out-Null
    Copy-Item -LiteralPath $Source -Destination $Target -Force
}

function Install-DirectoryClean {
    param(
        [string]$Source,
        [string]$Target,
        [string]$BackupRoot
    )

    if (-not (Test-Path -LiteralPath $Source)) {
        throw "Missing package folder: $Source"
    }

    if (Test-Path -LiteralPath $Target) {
        New-Item -ItemType Directory -Force -Path $BackupRoot | Out-Null
        Copy-Item -LiteralPath $Target -Destination (Join-Path $BackupRoot "Guerilla") -Recurse -Force
        Remove-Item -LiteralPath $Target -Recurse -Force
    }

    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $Target) | Out-Null
    Copy-Item -LiteralPath $Source -Destination $Target -Recurse -Force
}

$PackageRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$SourcePlugin = Join-Path $PackageRoot "PrismPlugin\Guerilla"
$SourceBootstrap = Join-Path $PackageRoot "GuerillaBootstrap"

$PrismRoot = Get-FullPath $PrismRoot
$GuerillaRoot = Get-FullPath $GuerillaRoot
$PrismPluginRoot = Get-FullPath $PrismPluginRoot

$PrismCore = Join-Path $PrismRoot "Scripts\PrismCore.py"
$GuerillaExe = Join-Path $GuerillaRoot "guerilla.exe"

if (-not (Test-Path -LiteralPath $PrismCore)) {
    throw "Prism was not found at: $PrismRoot"
}

if (-not (Test-Path -LiteralPath $GuerillaExe)) {
    throw "Guerilla Render was not found at: $GuerillaRoot"
}

$TargetPlugin = Join-Path $PrismPluginRoot "Guerilla"
$GuerillaPythonDir = Join-Path $GuerillaRoot "python"
$GuerillaPluginsDir = Join-Path $GuerillaRoot "plugins"

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$backupRoot = Join-Path "$env:USERPROFILE\Documents\Prism2\backups" "GuerillaPrismPlugin_$stamp"
$bootstrapBackup = Join-Path $backupRoot "GuerillaBootstrap"
$pluginBackup = Join-Path $backupRoot "PrismPlugin"

New-Item -ItemType Directory -Force -Path $backupRoot | Out-Null

Install-DirectoryClean -Source $SourcePlugin -Target $TargetPlugin -BackupRoot $pluginBackup
Install-File -Source (Join-Path $SourceBootstrap "PrismInit.py") -Target (Join-Path $GuerillaPythonDir "PrismInit.py") -BackupRoot $bootstrapBackup
Install-File -Source (Join-Path $SourceBootstrap "prism_guerilla.py") -Target (Join-Path $GuerillaPluginsDir "prism_guerilla.py") -BackupRoot $bootstrapBackup

[Environment]::SetEnvironmentVariable("PRISM_ROOT", $PrismRoot, "User")
[Environment]::SetEnvironmentVariable("PRISM_GUERILLA_PLUGIN", $TargetPlugin, "User")
[Environment]::SetEnvironmentVariable("GUERILLA_ROOT", $GuerillaRoot, "User")

Write-Host ""
Write-Host "Guerilla Prism plugin installed."
Write-Host "Prism plugin: $TargetPlugin"
Write-Host "Guerilla bootstrap: $GuerillaRoot"
Write-Host "Backup: $backupRoot"
Write-Host ""
Write-Host "Restart Guerilla Render before testing the Prism menu."
