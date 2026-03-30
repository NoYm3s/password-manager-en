# 📦 Build and Launch Instructions

## 🚀 Quick Launch (without building)

### macOS / Linux
```bash
cd /Users/noym3s/password_manager_en
./run_gui.sh
```

### Windows
```cmd
cd password_manager_en
venv\Scripts\activate
python gui_password_manager.py
```

---

## 🛠️ Building standalone application

### Prerequisites

1. Install dependencies (if not already installed):
```bash
cd /Users/noym3s/password_manager_en
source venv/bin/activate
pip install -r requirements.txt
```

---

### 🍎 Building for macOS (.app)

```bash
./build_macos.sh
```

**Result:** `dist/Password Manager.app`

**How to use:**
1. Copy `Password Manager.app` to Applications or flash drive
2. On first launch, macOS may show a warning:
   - Open **System Settings → Privacy & Security**
   - Click **Allow Anyway**
3. Application will create `passwords.db` in the same folder

**On flash drive:**
- Simply copy the `.app` file to flash drive
- Database will be created automatically on first launch

---

### 🪟 Building for Windows (.exe)

**Requirements:** Python 3.10+ installed on Windows

1. Copy `password_manager_en` folder to Windows PC
2. Open Command Prompt as Administrator
3. Run:

```cmd
cd password_manager_en
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
build_windows.bat
```

**Result:** `dist\PasswordManager.exe`

**How to use:**
1. Copy `PasswordManager.exe` to any location or flash drive
2. Double-click to launch
3. Application will create `passwords.db` in the same folder

**On flash drive:**
- Copy `PasswordManager.exe` to flash drive
- Application is ready to use on any Windows PC

---

## 📁 Structure after build

```
password_manager_en/
├── gui_password_manager.py    # GUI version
├── password_manager.py        # CLI version (core)
├── run_gui.sh                 # GUI launcher (macOS/Linux)
├── launch.sh                  # CLI launcher (macOS/Linux)
├── build_macos.sh             # .app build
├── build_windows.bat          # .exe build
├── requirements.txt           # Dependencies
├── venv/                      # Virtual environment
└── dist/                      # Built applications (after build)
    ├── Password Manager.app   # macOS
    └── PasswordManager.exe    # Windows
```

---

## 🔑 Important Notes

1. **Master Password** — Store it safely! There's no way to recover access without it.

2. **Database** (`passwords.db`) is created in the same folder where the application is launched.

3. **For flash drive:**
   - macOS: copy the `.app` file
   - Windows: copy the `.exe` file
   - Database will be created automatically on first launch

4. **Cross-platform compatibility:**
   - Database is compatible between macOS and Windows
   - You can use one flash drive on different systems

---

## ❓ Troubleshooting

### macOS: "App can't be opened"
1. Open **System Settings → Privacy & Security**
2. Find the blocking message
3. Click **Allow Anyway**

### Windows: "Missing DLL"
Run as Administrator or reinstall Visual C++ Redistributable

### Build errors
Make sure all dependencies are installed:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```
