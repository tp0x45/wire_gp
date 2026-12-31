# Run on Windows only, after building dist/wire_gp.exe. Compiles, installs, smoke-tests and uninstalls.
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$root = (Get-Location).Path
# The installer uses the production AppId. Refuse to touch any existing install.
foreach ($key in @('HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\WireGP.RetroRacing_is1','HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\WireGP.RetroRacing_is1','HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\WireGP.RetroRacing_is1')) {
    if (Test-Path $key) { throw 'Existing WIRE GP installation detected. Use a clean disposable Windows VM/runner.' }
}
$compiler = Get-Command ISCC.exe -ErrorAction SilentlyContinue
if ($compiler) { $iscc = $compiler.Source } else {
    $iscc = Join-Path ${env:ProgramFiles(x86)} 'Inno Setup 6\ISCC.exe'
}
if (-not (Test-Path $iscc)) { throw 'Install Inno Setup 6 before running this test.' }
& $iscc 'packaging\wire_gp.iss'
if ($LASTEXITCODE -ne 0) { throw 'Installer compilation failed' }
$setup = (Resolve-Path 'dist/wire_gp_v2.0.0-rc10-dev3_setup.exe').Path
$target = Join-Path ([System.IO.Path]::GetTempPath()) ('wire-gp-rc-' + [guid]::NewGuid().ToString('N'))
$captures = Join-Path $root 'dist\installed-smoke'
$env:SDL_VIDEODRIVER = 'dummy'
$env:SDL_AUDIODRIVER = 'dummy'
try {
    $p = Start-Process -FilePath $setup -ArgumentList @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',("/DIR=`"$target`"")) -Wait -PassThru
    if ($p.ExitCode -ne 0) { throw "Install failed: $($p.ExitCode)" }
    $p = Start-Process -FilePath (Join-Path $target 'wire_gp.exe') -ArgumentList @('--smoke-test','--capture-dir',("`"$captures`"")) -Wait -PassThru
    if ($p.ExitCode -ne 0) { throw "Installed smoke failed: $($p.ExitCode)" }
    $report = Get-Content (Join-Path $captures 'smoke-report.json') -Raw | ConvertFrom-Json
    if ($report.status -ne 'PASS' -or $report.world_cases -ne 56 -or $report.scaled_scene -ne 'PASS' -or $report.pit_scene -ne 'PASS' -or $report.release -ne '2.0.0-rc10-dev3') { throw 'Invalid installed smoke report' }
} finally {
    $uninstaller = Join-Path $target 'unins000.exe'
    if (Test-Path $uninstaller) {
        $p = Start-Process -FilePath $uninstaller -ArgumentList @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART') -Wait -PassThru
        if ($p.ExitCode -ne 0) { throw "Uninstall failed: $($p.ExitCode)" }
    }
}
if (Test-Path (Join-Path $target 'wire_gp.exe')) { throw 'Executable still installed' }
Write-Host 'Installer / installed executable / uninstall: PASS'
