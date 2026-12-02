@echo off
REM Build YOLO-Detector.exe (CPU-only, supports .pt models of every Ultralytics task)
REM Requirements (one time):
REM   py -3.12 -m venv .venv
REM   .venv\Scripts\python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
REM   .venv\Scripts\python -m pip install -U ultralytics pyinstaller
cd /d %~dp0
rmdir /s /q build dist 2>nul
.venv\Scripts\pyinstaller --noconfirm --clean --windowed --onedir --name YOLO-Detector ^
  --collect-data ultralytics --collect-submodules ultralytics --collect-all torchvision ^
  --exclude-module tensorboard --exclude-module IPython --exclude-module jupyter ^
  --exclude-module polars --exclude-module polars_runtime_32 --exclude-module pandas ^
  yolo_detector.py
copy /y README_TH.txt dist\YOLO-Detector\README_TH.txt
echo Done: dist\YOLO-Detector\YOLO-Detector.exe
