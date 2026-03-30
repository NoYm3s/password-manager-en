@echo off
REM Windows application build script (.exe)
REM Run in virtual environment

echo 🔐 Building Password Manager for Windows...

REM Activate venv if not activated
if "%VIRTUAL_ENV%"=="" (
    call venv\Scripts\activate.bat
)

REM Remove old builds
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build
if exist *.spec del /q *.spec

REM Build with PyInstaller and icon
pyinstaller ^
    --name "PasswordManager" ^
    --windowed ^
    --onedir ^
    --icon=app_icon.ico ^
    --add-data "password_manager.py;." ^
    --hidden-import cryptography ^
    gui_password_manager.py

REM Check success
if exist "dist\PasswordManager\PasswordManager.exe" (
    echo ✅ Build completed!
    echo 📦 Application: dist\PasswordManager\PasswordManager.exe
    echo.
    echo For flash drive usage:
    echo 1. Copy ENTIRE PasswordManager folder to flash drive
    echo 2. Application will create passwords.db in same folder
    echo.
    echo OR copy only PasswordManager.exe - database will be created in same folder
) else (
    echo ❌ Build failed!
    exit /b 1
)
