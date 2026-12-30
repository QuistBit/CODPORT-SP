$ErrorActionPreference = 'Stop'
$depRoot = $PSScriptRoot
$fso = New-Object -ComObject Scripting.FileSystemObject
$depShort = $fso.GetFolder($depRoot).ShortPath
$cmake = 'C:\Program Files\Microsoft Visual Studio\18\Community\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe'
$toolchain = 'C:\Program Files\Microsoft Visual Studio\18\Community\VC\vcpkg\scripts\buildsystems\vcpkg.cmake'
$sourceRoot = "$depShort\source\freerdp-3.34.1"
$buildRoot = "$depShort\rdpbuild"
$installedRoot = "$depShort\vcpkg_installed"
if (!(Test-Path -LiteralPath "$installedRoot\x64-windows\lib\libssl.lib")) { throw 'Private OpenSSL not ready' }
& $cmake --preset minimal-library -S $sourceRoot -B $buildRoot -G 'Visual Studio 18 2026' -A x64 `
  "-DCMAKE_TOOLCHAIN_FILE=$toolchain" "-DVCPKG_INSTALLED_DIR=$installedRoot" -DVCPKG_MANIFEST_INSTALL=OFF `
  -DCMAKE_MSVC_RUNTIME_LIBRARY=MultiThreadedDLL `
  -DBUILD_SHARED_LIBS=OFF -DWITH_CLIENT=ON -DWITH_CLIENT_COMMON=ON -DWITH_CLIENT_WINDOWS=OFF `
  -DWITH_CLIENT_SDL=OFF -DWITH_SAMPLE=ON -DWITH_X11=OFF -DWITH_SERVER=OFF -DWITH_PROXY_APP=OFF `
  -DWITH_SHADOW=OFF -DWITH_CLIENT_INTERFACE=OFF -DWITH_SMARTCARD_EMULATE=OFF `
  -DWITH_WINPR_TOOLS=OFF -DWITH_WINPR_TOOLS_CLI=OFF -DWITH_WIN_CONSOLE=ON `
  -DWITH_AAD=OFF -DWITH_WEBVIEW=OFF -DWITH_SSO_MIB=OFF -DWITH_FREERDP_DEPRECATED=OFF `
  -DCHANNEL_RDPECAM=OFF -DCHANNEL_RDPECAM_CLIENT=OFF -DCHANNEL_RDP2TCP=OFF `
  -DCHANNEL_SSHAGENT=OFF -DCHANNEL_PRINTER=OFF -DCHANNEL_PRINTER_CLIENT=OFF `
  -DWITHOUT_FREERDP_3x_DEPRECATED=ON -DBUILD_TESTING=OFF *> "$depRoot\configure.log"
if ($LASTEXITCODE -ne 0) { Get-Content -LiteralPath "$depRoot\configure.log" -Tail 70; exit $LASTEXITCODE }
& $cmake --build $buildRoot --config Release --target sfreerdp --parallel 3 *> "$depRoot\build.log"
$buildExit = $LASTEXITCODE
Get-Content -LiteralPath "$depRoot\build.log" -Tail 70
exit $buildExit
