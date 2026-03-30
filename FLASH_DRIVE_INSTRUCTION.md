# 📁 How to Copy App to Flash Drive

## 🍎 macOS

### After build (`./build_macos.sh`):

1. **Insert flash drive** into Mac
2. **Open Finder** → locate your flash drive
3. **Copy** the folder:
   ```
   /Users/noym3s/password_manager_en/dist/PasswordManager.app
   ```
   to flash drive

4. **Done!** You can now run the app from flash drive on any Mac

### ⚠️ First launch on macOS:
- May show "Unable to open..." warning
- Solution: **System Settings → Privacy & Security → Allow Anyway**
- Or: right-click → Open → Open

---

## 🪟 Windows

### Build on Windows:

1. **Copy folder** `password_manager_en` to Windows PC
2. **Open Command Prompt** in folder
3. **Run:**
   ```cmd
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   build_windows.bat
   ```

4. **After build** copy to flash drive:
   - **Option 1 (recommended):** entire `dist\PasswordManager` folder
   - **Option 2:** only `dist\PasswordManager\PasswordManager.exe`

### Usage:
- Insert flash drive into any Windows PC
- Run `PasswordManager.exe`
- Application will create `passwords.db` in same folder

---

## 🔄 Cross-platform Compatibility

✅ **Database is compatible** between macOS and Windows!

You can:
- Create database on Mac
- Open on Windows (and vice versa)

**Important:** database (`passwords.db`) is created in the same folder where app is launched.

---

## 📦 What's on Flash Drive

### macOS:
```
USB-Flash/
└── PasswordManager.app    # ~100 MB
```

### Windows:
```
USB-Flash/
└── PasswordManager/
    ├── PasswordManager.exe    # ~15 MB
    ├── libraries...           # other files
    └── passwords.db           # created on first launch
```

---

## 🔐 Important

- **Master Password** is the same on all devices
- **Database** is stored next to application
- **Make backup** of `passwords.db` separately!

---

## 🚀 Quick Start after installing on flash drive

### macOS:
1. Insert flash drive
2. Open `PasswordManager.app`
3. Enter master password

### Windows:
1. Insert flash drive
2. Run `PasswordManager.exe`
3. Enter master password
