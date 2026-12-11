$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root
$Tools = Join-Path $Root ".build_tools"
$PyDir = Join-Path $Tools "Python311"
$InnoDir = Join-Path $Tools "InnoSetup"
$VlcDir = Join-Path $Root "vlc_runtime"
$RedistDir = Join-Path $Root "redist"
$DistDir = Join-Path $Root "dist"
$BuildDir = Join-Path $Root "build"
$ReleaseDir = Join-Path $Root "release"
$PythonVersion = "3.11.9"
$VlcVersion = "3.0.21"
New-Item -ItemType Directory -Force -Path $Tools, $ReleaseDir, $RedistDir | Out-Null
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$ProgressPreference = "SilentlyContinue"

function Download-File(
    [string]$Url,
    [string]$Path,
    [long]$MinimumBytes = 100000,
    [string]$FallbackUrl = ""
) {
    # Never treat a partial download as a valid cached file.
    if ((Test-Path $Path) -and (Get-Item $Path).Length -ge $MinimumBytes) {
        Write-Host "Using cached file: $Path" -ForegroundColor Green
        return
    }

    $urls = @($Url)
    if (![string]::IsNullOrWhiteSpace($FallbackUrl)) {
        $urls += $FallbackUrl
    }

    $tempPath = "$Path.download"
    $curlCommand = Get-Command "curl.exe" -ErrorAction SilentlyContinue
    if (!$curlCommand) {
        throw "curl.exe is not available on this Windows runner."
    }

    if (Test-Path $Path) {
        Remove-Item $Path -Force
    }

    foreach ($currentUrl in $urls) {
        for ($attempt = 1; $attempt -le 4; $attempt++) {
            try {
                if (Test-Path $tempPath) {
                    Remove-Item $tempPath -Force
                }

                Write-Host "Downloading (attempt $attempt/4): $currentUrl" -ForegroundColor Cyan

                & $curlCommand.Source `
                    --location `
                    --fail `
                    --silent `
                    --show-error `
                    --retry 3 `
                    --retry-all-errors `
                    --retry-delay 3 `
                    --connect-timeout 30 `
                    --output $tempPath `
                    $currentUrl

                if ($LASTEXITCODE -ne 0) {
                    throw "curl.exe exited with code $LASTEXITCODE."
                }

                if (!(Test-Path $tempPath)) {
                    throw "The download did not create a file."
                }

                $downloadedBytes = (Get-Item $tempPath).Length
                if ($downloadedBytes -lt $MinimumBytes) {
                    throw "Downloaded file is too small: $downloadedBytes bytes; expected at least $MinimumBytes."
                }

                Move-Item -LiteralPath $tempPath -Destination $Path -Force
                Write-Host "Download verified: $Path ($downloadedBytes bytes)" -ForegroundColor Green
                return
            }
            catch {
                Write-Host "Download attempt failed: $($_.Exception.Message)" -ForegroundColor Yellow
                if (Test-Path $tempPath) {
                    Remove-Item $tempPath -Force
                }
                if ($attempt -lt 4) {
                    Start-Sleep -Seconds 5
                }
            }
        }
    }

    throw "All download attempts failed: $Path"
}

try {
    Write-Host "`n[1/7] Preparing isolated build Python (not installed for the end user)..." -ForegroundColor Yellow
    $PythonExe = Join-Path $PyDir "python.exe"
    if (!(Test-Path $PythonExe)) {
        New-Item -ItemType Directory -Force -Path $PyDir | Out-Null
        $pythonInstaller = Join-Path $Tools "python-$PythonVersion-amd64.exe"
        Download-File "https://www.python.org/ftp/python/$PythonVersion/python-$PythonVersion-amd64.exe" $pythonInstaller 10000000
        $args = @('/quiet', 'InstallAllUsers=0', "TargetDir=`"$PyDir`"", 'Include_pip=1', 'Include_test=0', 'Include_launcher=0', 'PrependPath=0', 'Shortcuts=0')
        $proc = Start-Process -FilePath $pythonInstaller -ArgumentList $args -Wait -PassThru
        if ($proc.ExitCode -ne 0 -and !(Test-Path $PythonExe)) { throw "Python build runtime setup failed: $($proc.ExitCode)" }
    }
    if (!(Test-Path $PythonExe)) { throw "Temporary build Python was not created." }

    Write-Host "`n[2/7] Downloading bundled VLC x64 runtime..." -ForegroundColor Yellow
    $VlcDll = Join-Path $VlcDir "libvlc.dll"
    if (!(Test-Path $VlcDll) -or !(Test-Path (Join-Path $VlcDir "plugins"))) {
        $vlcZip = Join-Path $Tools "vlc-$VlcVersion-win64.zip"
        Download-File `
            "https://get.videolan.org/vlc/$VlcVersion/win64/vlc-$VlcVersion-win64.zip" `
            $vlcZip `
            20000000 `
            "https://download.videolan.org/pub/videolan/vlc/$VlcVersion/win64/vlc-$VlcVersion-win64.zip"

        $extract = Join-Path $Tools "vlc_extract"
        if (Test-Path $extract) { Remove-Item $extract -Recurse -Force }
        Expand-Archive -LiteralPath $vlcZip -DestinationPath $extract -Force
        $lib = Get-ChildItem -Path $extract -Filter "libvlc.dll" -Recurse | Select-Object -First 1
        if (!$lib) { throw "VLC archive does not contain libvlc.dll." }
        if (Test-Path $VlcDir) { Remove-Item $VlcDir -Recurse -Force }
        New-Item -ItemType Directory -Force -Path $VlcDir | Out-Null
        Copy-Item -Path (Join-Path $lib.Directory.FullName "*") -Destination $VlcDir -Recurse -Force
    }
    if (!(Test-Path $VlcDll) -or !(Test-Path (Join-Path $VlcDir "plugins"))) { throw "VLC runtime is incomplete." }

    Write-Host "`n[3/7] Downloading Microsoft Visual C++ x64 runtime for offline installation..." -ForegroundColor Yellow
    $vcRedist = Join-Path $RedistDir "vc_redist.x64.exe"
    Download-File "https://aka.ms/vs/17/release/vc_redist.x64.exe" $vcRedist 5000000

    Write-Host "`n[4/7] Installing build dependencies into the temporary build environment..." -ForegroundColor Yellow
    & $PythonExe -m pip install --disable-pip-version-check --upgrade pip
    if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed." }
    & $PythonExe -m pip install --disable-pip-version-check -r (Join-Path $Root "requirements.txt")
    if ($LASTEXITCODE -ne 0) { throw "Installing project requirements failed." }

   Write-Host "`n[5/7] Generating application assets..." -ForegroundColor Yellow
$env:PYTHONIOENCODING = "utf-8"
& $PythonExe (Join-Path $Root "make_assets.py")
if ($LASTEXITCODE -ne 0) { throw "Asset generation failed." }

    Write-Host "`n[6/7] Building standalone KRAI PLAYER files..." -ForegroundColor Yellow
    if (Test-Path $DistDir) { Remove-Item $DistDir -Recurse -Force }
    if (Test-Path $BuildDir) { Remove-Item $BuildDir -Recurse -Force }
    $addAssets = "assets;assets"
   $addVlc = "$($VlcDir);vlc"
    & $PythonExe -m PyInstaller --noconfirm --clean --windowed --onedir --name KRAI_PLAYER --icon (Join-Path $Root "assets\krai.ico") --add-data $addAssets --add-data $addVlc --collect-all PySide6 --collect-all shiboken6 --collect-all mutagen --hidden-import vlc (Join-Path $Root "main.py")
    if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed." }
    $appExe = Join-Path $DistDir "KRAI_PLAYER\KRAI_PLAYER.exe"
    if (!(Test-Path $appExe)) { throw "PyInstaller did not create KRAI_PLAYER.exe." }
    $appVlcDir = Join-Path $DistDir "KRAI_PLAYER\vlc"

if (Test-Path $appVlcDir) {
    Remove-Item $appVlcDir -Recurse -Force
}

New-Item -ItemType Directory -Force -Path $appVlcDir | Out-Null

Copy-Item -Path (Join-Path $VlcDir "*") -Destination $appVlcDir -Recurse -Force

if (!(Test-Path (Join-Path $appVlcDir "libvlc.dll"))) {
    throw "VLC copy failed: libvlc.dll is missing."
}

if (!(Test-Path (Join-Path $appVlcDir "plugins"))) {
    throw "VLC copy failed: plugins folder is missing."
}

Write-Host "VLC runtime successfully copied into application." -ForegroundColor Green

    Write-Host "`n[6.5/7] Launching the frozen Windows application for a startup smoke test..." -ForegroundColor Yellow
    $smokeProcess = Start-Process -FilePath $appExe -PassThru
    Start-Sleep -Seconds 10
    $smokeProcess.Refresh()
    if ($smokeProcess.HasExited) {
        throw "Frozen KRAI_PLAYER.exe exited during the startup smoke test (code $($smokeProcess.ExitCode))."
    }
    Stop-Process -Id $smokeProcess.Id -Force -ErrorAction SilentlyContinue
    Write-Host "Frozen application startup smoke test passed." -ForegroundColor Green

    Write-Host "`n[7/7] Preparing Inno Setup and compiling the offline installer..." -ForegroundColor Yellow
    $iscc = Join-Path $InnoDir "ISCC.exe"
    if (!(Test-Path $iscc)) {
        $innoSetup = Join-Path $Tools "innosetup.exe"
        Download-File "https://github.com/jrsoftware/issrc/releases/download/is-7_1_1/innosetup-7.1.1-x64.exe" $innoSetup 5000000
        $proc = Start-Process -FilePath $innoSetup -ArgumentList @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',"/DIR=`"$InnoDir`"") -Wait -PassThru
        if ($proc.ExitCode -ne 0 -and !(Test-Path $iscc)) { throw "Inno Setup installation failed: $($proc.ExitCode)" }
    }
    if (!(Test-Path $iscc)) {
        $found = Get-ChildItem -Path $Tools -Filter "ISCC.exe" -Recurse | Select-Object -First 1
        if ($found) { $iscc = $found.FullName }
    }
    if (!(Test-Path $iscc)) { throw "Inno Setup compiler was not found." }
    & $iscc (Join-Path $Root "installer\KRAI_Setup.iss")
    if ($LASTEXITCODE -ne 0) { throw "Inno Setup compilation failed." }
    $installer = Join-Path $ReleaseDir "KRAI_Setup.exe"
    if (!(Test-Path $installer)) { throw "Installer file was not created." }
    Write-Host "`nBUILD COMPLETED SUCCESSFULLY!" -ForegroundColor Green
    Write-Host "Offline installer: $installer" -ForegroundColor Green
    Write-Host ("Size: {0:N1} MB" -f ((Get-Item $installer).Length / 1MB))
    Write-Host "The target PC does NOT need Python, VLC, pip, or internet access."
    exit 0
} catch {
    Write-Host "`nBUILD ERROR: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Build cache is preserved in .build_tools. Fix the issue and run the BAT file again."
    exit 1
}
