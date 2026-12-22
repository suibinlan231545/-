@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PY="
py -3.13 -c "import torch, torchvision, cv2, tkinter" >nul 2>nul && set "PY=py -3.13"
if not defined PY (
  if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" (
    "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" -c "import torch, torchvision, cv2, tkinter" >nul 2>nul && set "PY=%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
  )
)
if not defined PY (
  python -c "import torch, torchvision, cv2, tkinter" >nul 2>nul && set "PY=python"
)
if not defined PY (
  py -3 -c "import torch, torchvision, cv2, tkinter" >nul 2>nul && set "PY=py -3"
)
if not defined PY (
  echo [ERROR] Python with torch/torchvision/cv2/tkinter not found. Run: pip install -r requirements.txt
  pause
  exit /b 1
)
%PY% gui_app.py %*
if errorlevel 1 pause