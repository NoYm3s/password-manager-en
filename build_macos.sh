#!/bin/bash
# macOS application build script (.app)
# Run in virtual environment

echo "🔐 Building Password Manager for macOS..."

# Activate venv if not activated
if [ -z "$VIRTUAL_ENV" ]; then
    source venv/bin/activate
fi

# Remove old builds
rm -rf dist build __pycache__ *.spec

# Build with PyInstaller and icon
pyinstaller \
    --name "PasswordManager" \
    --windowed \
    --onedir \
    --icon=app_icon.icns \
    --add-data "password_manager.py:." \
    --osx-bundle-identifier "com.passwordmanager.app" \
    --hidden-import cryptography \
    gui_password_manager.py

# Check success
if [ -d "dist/PasswordManager.app" ]; then
    echo "✅ Build completed!"
    echo "📦 Application: dist/PasswordManager.app"
    echo ""
    echo "To install:"
    echo "1. Copy PasswordManager.app to Applications or flash drive"
    echo "2. On first launch, you may need:"
    echo "   System Settings → Privacy & Security → Allow Anyway"
else
    echo "❌ Build failed!"
    exit 1
fi
