# 📺 Discord Multi-Screen

A high-performance Windows desktop application built in Python that allows users to "clone" and crop specific areas of Discord Pop-out windows (like streams or video calls) into multiple independent, resizable, and always-on-top windows.

---

## 📋 Features

* **Multi-Window Support**: Capture multiple Discord streams or windows simultaneously.
* **Custom Region Selection**: Draw a specific rectangle (ROI) on any Discord window to capture only what you want to see.
* **Background Capture**: Works even if the source Discord window is covered by other applications (uses `PrintWindow` API).
* **Perfect Center Zoom**: Double-click or maximize to instantly center the stream on your monitor.
* **Bilingual Interface**: Toggle between **Portuguese (PT)** and **English (EN)** with one click.
* **Hardware Efficient**: Uses NumPy and OpenCV for fast image processing with low CPU overhead.
* **Modern UI**: Clean "Dark Mode" interface powered by `CustomTkinter`.

---

## 🛠️ Technologies

* **Python 3.10+**
* **CustomTkinter**: Modern UI components.
* **OpenCV & NumPy**: Real-time image processing and cropping.
* **PyWin32 (win32gui, win32ui)**: Deep integration with the Windows API for window capturing.
* **Pillow (PIL)**: Image rendering and icon management.
* **Ctypes**: Interaction with system-level kernel and user32 libraries.

---

## 📦 Installation

### 1. Requirements
Ensure you are running **Windows** (the application relies on Win32 APIs).

### 2. Clone the repository
```bash
git clone https://github.com/YangSafe60/discord_multiscreen.git
cd discord_multiscreen
```

### 3. Install dependencies
```bash
pip install customtkinter opencv-python numpy pywin32 Pillow
```

### 4. Run the application
```bash
python main.py
```

---

## 📖 How to Use

1.  **Open Discord**: Start a stream or open a video call in a "Pop-out" window.
2.  **Refresh**: Click the 🔄 button in the app to detect active Discord windows.
3.  **Select Window**: Choose the desired Discord window from the dropdown menu.
4.  **Add Screen**: Click **"➕ ADD NEW SCREEN"**.
5.  **Define Area**: A snapshot will cover your screen. **Click and drag** to draw the box you want to capture, then release.
6.  **Manage**: A new window appears with your stream. You can resize it, move it, or create more windows from the same or different sources.

---

## 🗂️ Project Structure

```text
DiscordMultiScreen/
├── main.py              # Main Application (GUI & Logic)
├── logo.ico             # Application Icon
├── README.md            # Documentation
└── (Future Modules)
    ├── capture_engine.py # Window capture logic
    └── ui_components.py  # Custom UI elements
```

---

## 🐛 Troubleshooting

| Issue | Cause | Solution |
| :--- | :--- | :--- |
| **"No Pop-out detected"** | Discord window is not in Pop-out mode. | Use the "Pop Out" button in Discord to detach the stream/video. |
| **Error: Window minimized** | Windows cannot capture a minimized window. | Keep the Discord window open (it can be behind other windows, but not minimized to taskbar). |
| **Laggy Stream** | High CPU usage or high resolution. | Reduce the size of the source Discord window or close unnecessary background apps. |
| **Selection window is black** | Graphics driver or permission issue. | Run the script as **Administrator** or update GPU drivers. |

---

## 📝 Important Notes

* **Hardware Acceleration**: If the capture appears black, try disabling "Hardware Acceleration" in Discord Settings (Advanced).
* **Windows Only**: This application uses `win32gui`, meaning it is incompatible with macOS or Linux.
* **Always on Top**: Currently, child windows are created as `Toplevel` widgets. Use the OS controls to snap them as needed.

---

## 🤝 Contributing

1. **Fork** the project.
2. Create your **Feature Branch** (`git checkout -b feature/AmazingFeature`).
3. **Commit** your changes (`git commit -m 'Add some AmazingFeature'`).
4. **Push** to the branch (`git push origin feature/AmazingFeature`).
5. Open a **Pull Request**.

---

## 📄 License

Distributed under the **MIT License**. See `LICENSE` for more information.

**Developed by:** YangSafe60