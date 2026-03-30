#!/bin/bash
# Script to copy files for Windows build to flash drive

# Define path to flash drive (change to yours)
FLASH_DRIVE="/Volumes"

echo "📁 Copying files for Windows build..."
echo ""

# Create folder on flash drive
DEST="$FLASH_DRIVE/password_manager_en"
mkdir -p "$DEST"

# Copy files
FILES=(
    "build_windows.bat"
    "requirements.txt"
    "gui_password_manager.py"
    "password_manager.py"
    "app_icon.ico"
    "WINDOWS_FLASH_DRIVE.md"
    "README.md"
)

for file in "${FILES[@]}"; do
    if [ -f "$file" ]; then
        cp "$file" "$DEST/"
        echo "✅ Copied: $file"
    else
        echo "❌ Not found: $file"
    fi
done

echo ""
echo "✅ Done!"
echo "📦 Files copied to: $DEST"
echo ""
echo "📝 Instructions:"
echo "   1. Insert flash drive into Windows PC"
echo "   2. Copy password_manager_en folder to computer"
echo "   3. Follow instructions in WINDOWS_FLASH_DRIVE.md"
