@echo off
rem The planner: a page in the browser where the talent trees and the skills are planned. What is saved lies in docs\plans. How it works: tools\planner\README.md
title Zite World: the planner. Close this window when you are done
cd /d "%~dp0"
set "NODE=node"
where node >nul 2>&1 || set "NODE=%ProgramFiles%\nodejs\node.exe"
"%NODE%" tools\planner\server.mjs %*
if errorlevel 1 (
  echo.
  echo The planner did not start. It needs Node, which is free, from nodejs.org.
  pause
)
