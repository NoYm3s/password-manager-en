# 📁 How to Transfer App to Windows via Flash Drive

## 📦 What to do on macOS (now):

1. **Copy these files to flash drive:**
   ```
   /Users/noym3s/password_manager_en/
   ├── build_windows.bat      # Build script
   ├── requirements.txt       # Dependencies
   ├── gui_password_manager.py
   ├── password_manager.py
   └── app_icon.ico           # Icon
   ```

2. **OR simply copy the entire** `password_manager_en` folder to flash drive

---

## 🪟 What to do on Windows PC:

### Step 1: Preparation

1. **Insert flash drive** into Windows PC
2. **Copy the folder** `password_manager_en` to desktop or convenient location
3. **Open Command Prompt** (cmd) as Administrator:
   - Press `Win + X`
   - Select "Terminal (Admin)" or "Command Prompt (Admin)"

### Step 2: Install Python (if not installed)

1. Open browser, go to https://python.org
2. Download **Python 3.12** for Windows
3. Run installer
4. ✅ Check **"Add Python to PATH"**
5. Click **"Install Now"**

### Step 3: Build Application

1. **Open Command Prompt** (cmd)
2. **Navigate to folder:**
   ```cmd
   cd Desktop\password_manager_en
   ```

3. **Create virtual environment:**
   ```cmd
   python -m venv venv
   ```

4. **Activate it:**
   ```cmd
   venv\Scripts\activate
   ```
   (should see `(venv)` at beginning of line)

5. **Install dependencies:**
   ```cmd
   pip install -r requirements.txt
   ```

6. **Run build:**
   ```cmd
   build_windows.bat
   ```

   Wait for completion (2-5 minutes)

### Step 4: Copy to Flash Drive

After build, `dist\PasswordManager\` will appear

**Copy to flash drive:**
- **Option 1:** Entire `dist\PasswordManager\` folder (~150 MB)
- **Option 2:** Only `dist\PasswordManager\PasswordManager.exe` (~15 MB)

---

## ✅ Usage on any Windows PC:

1. **Insert flash drive** into computer
2. **Run** `PasswordManager.exe`
3. **Enter master password** (or create new on first launch)

---

## 📊 Structure after build (Windows):

```
password_manager_en/
├── dist/
│   └── PasswordManager/
│       ├── PasswordManager.exe    # ← Run this!
│       ├── libraries...           # Application files
│       └── passwords.db           # Created on first launch
├── venv/                          # Virtual environment
├── build_windows.bat
├── requirements.txt
└── ...source files
```

---

## 🔐 Important:

1. **Master Password** — same on all devices
2. **Database** (`passwords.db`) is created in `Documents/PasswordManager/`
3. **For portability** — copy database to flash drive with application

---

## ❓ Troubleshooting:

### "Python not found"
- Install Python from https://python.org
- Restart Command Prompt

### "pip not found"
```cmd
python -m pip install -r requirements.txt
```

### Build error
- Make sure all dependencies are installed:
  ```cmd
  pip install --upgrade pip
  pip install -r requirements.txt
  build_windows.bat
  ```

### Antivirus blocking
- Add exception for application folder
- Or temporarily disable antivirus during build

---

## 🚀 Quick Start (for experienced):

```cmd
cd Desktop\password_manager_en
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
build_windows.bat

REM Done! Copy dist\PasswordManager to flash drive
```
