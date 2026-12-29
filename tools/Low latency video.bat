@echo off
rem Double-click: Skydroid picture with the smallest delay, through ffplay (see low_latency_video.ps1). No admin rights needed.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0low_latency_video.ps1"
