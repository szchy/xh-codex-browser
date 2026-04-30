@echo off
setlocal
cd /d %~dp0
python -m PyInstaller ^
  -y ^
  --noconsole ^
  --clean ^
  --onedir ^
  --name XH-CODEX-Browser ^
  --icon assets\xh2_star.ico ^
  --add-data "assets;assets" ^
  main.py
endlocal
