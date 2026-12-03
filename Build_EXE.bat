@echo off
chcp 65001 >nul
setlocal
where py >nul 2>nul
if errorlevel 1 (
  echo Máy này chưa có Python Launcher. Hãy dùng GitHub Actions theo hướng dẫn trong README.md để tạo EXE mà không cần cài Python trên máy.
  pause
  exit /b 1
)
py -m pip install --upgrade pyinstaller
if errorlevel 1 goto failed
py -m PyInstaller --noconfirm --clean --onefile --windowed --name HanziVocabulary hanzi_vocab_app.py
if errorlevel 1 goto failed
echo.
echo Da tao EXE tai thu muc dist\HanziVocabulary.exe
pause
exit /b 0
:failed
echo Tao EXE that bai. Hay kiem tra ket noi mang va Python.
pause
exit /b 1
