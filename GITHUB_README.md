# Password Manager

🔐 Cross-platform password manager with GUI and encryption.

## ✨ Features

- 🎲 **Password Generation** — Cryptographically secure passwords
- 📊 **Strength Checking** — 100-point score evaluation
- 🔐 **AES-GCM Encryption** — Secure storage with master password
- 🔍 **Search** — Fast search by service names
- 🖥️ **GUI Interface** — Modern CustomTkinter interface
- 🌐 **Cross-platform** — macOS + Windows
- 🎯 **Easter Egg** — Try entering `/admin/` everywhere 😉

## 🚀 Quick Start

### GUI Version
```bash
./run_gui.sh
```

### Terminal Version
```bash
./launch.sh
```

## 📦 Building the Application

### macOS
```bash
./build_macos.sh
```
Result: `dist/PasswordManager.app`

### Windows
```cmd
build_windows.bat
```
Result: `dist\PasswordManager.exe`

📖 Detailed instructions: [BUILD_INSTRUCTION.md](BUILD_INSTRUCTION.md)

## 📁 Flash Drive Transfer

### macOS
Copy `dist/PasswordManager.app` to flash drive

### Windows
1. Copy files to Windows PC
2. Run:
```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
build_windows.bat
```
3. Copy `dist\PasswordManager` to flash drive

📖 Instructions: [WINDOWS_FLASH_DRIVE.md](WINDOWS_FLASH_DRIVE.md)

## 🔒 Security

- PBKDF2-HMAC-SHA256 (100,000 iterations) for key derivation
- AES-GCM encryption
- Database stored in `~/Documents/PasswordManager/`

## 🧪 Tests

```bash
python -m pytest test_password_manager.py -v
```

## 📸 Screenshots

### Main Screen
![Main Screen](screenshots/main.png)

### Password Generator
![Generator](screenshots/generator.png)

## 🛠️ Requirements

- Python 3.10+
- cryptography >= 41.0.0
- customtkinter >= 5.2.0

## 📄 Project Structure

```
password_manager_en/
├── gui_password_manager.py    # GUI version
├── password_manager.py        # CLI version + core
├── test_password_manager.py   # Tests
├── requirements.txt           # Dependencies
├── build_macos.sh             # macOS build
├── build_windows.bat          # Windows build
├── run_gui.sh                 # GUI launcher
├── launch.sh                  # CLI launcher
└── docs/
    ├── BUILD_INSTRUCTION.md
    ├── WINDOWS_FLASH_DRIVE.md
    └── FLASH_DRIVE_INSTRUCTION.md
```

## 🎯 Easter Egg

Enter `/admin/` in Service, Username, and Password fields when adding...

## 📄 License

MIT

## 👤 Author

Semyon Rybkin

---
**ZirCTF{p4y_t0_z1r_2026}** 🚩
