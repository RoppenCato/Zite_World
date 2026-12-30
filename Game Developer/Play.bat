@echo off
rem Starts the game. The Godot program (godotengine.org, 4.8 or later) lies in one of these folders: the same list as in tools\godot.sh.
cd /d "%~dp0"
for %%d in (engine ..\engine ..\..\engine "C:\dev\Baldr\engine" "C:\dev\SG 3D\engine") do for %%g in ("%%~d\Godot_v4*_win64.exe") do (
  if not exist game\.godot\imported (
    echo The first start on this computer: every model and picture is read in once. This takes some minutes.
    "%%~fg" --headless --path game --import >nul 2>&1
  )
  start "" "%%~fg" --path game -- full %*
  exit /b
)
echo No Godot found: lay Godot_v4.8-stable_win64.exe in the folder engine\ (it is free, from godotengine.org).
pause
