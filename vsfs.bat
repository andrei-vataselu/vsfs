@echo off
:: dev env only: run the VSFS CLI from the repo without manual uv/venv activation.
setlocal
:: Make uv discoverable even if this shell started before uv was added to PATH.
set "PATH=%USERPROFILE%\.local\bin;%PATH%"

where uv >nul 2>nul
if not errorlevel 1 goto run_uv
if exist "%~dp0.venv\Scripts\vsfs.exe" goto run_venv

echo vsfs: uv not found and .venv missing. Install uv or run "uv sync" first.>&2
exit /b 1

:run_uv
uv run vsfs %*
exit /b %ERRORLEVEL%

:run_venv
"%~dp0.venv\Scripts\vsfs.exe" %*
exit /b %ERRORLEVEL%
