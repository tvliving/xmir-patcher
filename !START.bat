@echo off
chcp 65001 >NUL
SET PYTHONUNBUFFERED=TRUE
SET PYTHONIOENCODING=utf-8
SET PYTHONUTF8=1
start cmd /k python\python.exe menu.py
