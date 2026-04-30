@echo off
setlocal
cd /d %~dp0
call build_exe.bat
python make_installer_payload.py
python -m PyInstaller ^
  -y ^
  --noconsole ^
  --onefile ^
  --name XH-CODEX-Installer ^
  --icon assets\xh2_star.ico ^
  --add-data "assets;assets" ^
  --add-data "build\installer_payload\browser_payload.zip;payload" ^
  installer.py
endlocal
