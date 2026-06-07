# 👁️ VisionMate AI

> **A Smart Accessibility Assistant for Visually Impaired Users**  
> VisionMate AI is a smart desktop application designed to help blind and visually impaired individuals navigate their surroundings safely. By converting live video from a webcam into real-time audio descriptions and spoken warnings, it acts as a virtual companion for everyday navigation.

[![Python Version](https://img.shields.io/badge/python-3.9%20%7C%203.10%20%7C%203.11-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011%20(64--bit)-lightgrey.svg)](#)
[![UI Framework](https://img.shields.io/badge/UI-PySide6%20(Qt%206)-orange.svg)](#)

---

## 📸 Application Screenshot

> [!IMPORTANT]
> **Action Required:** Capture a screenshot of the running application, save it as `screenshot.png` inside the `assets/` directory, and it will render below.

![VisionMate AI Interface](assets/screenshot.png)

---

## 🌟 Key Features

*   **🔍 Real-Time Object Detection:** Instantly spots 80 everyday items (such as chairs, tables, keys, cups, and people) using a local AI model.
*   **📏 Distance Estimation:** Computes how far away objects are in meters, helping you avoid bumps and navigate rooms confidently.
*   **🚨 Smart Obstacle Warnings:** Automatically identifies hazardous obstacles (like stairs, vehicles, desks, or closed doors) and calls out urgent audio warnings if you get too close.
*   **🎙️ Hands-Free Voice Commands:** Control the entire app using your voice. Simply speak commands like *"describe surroundings"* or *"enable obstacle mode"* to control the assistant.
*   **🔒 100% Offline & Private:** All processing runs locally on your PC. No data is sent to the cloud, ensuring total user privacy and zero internet lag.
*   **🖥️ Cyberpunk High-Contrast UI:** A dark theme with glowing neon accents and live visual waveforms designed to be highly readable for low-vision users.

---

## 🏗️ System Architecture & Data Flow

VisionMate AI processes live camera feeds and listens for voice commands at the same time without freezing or slowing down your screen.

```mermaid
graph TD
    %% Inputs
    Cam[📹 Live Webcam Feed] --> Core[⚙️ VisionMate Core Engine]
    Mic[🎤 Voice Commands] --> Core
    
    %% Processing
    subgraph AI [Local AI Processing]
        Core --> YOLO[🧠 YOLOv8 Object Detector]
        YOLO --> Dist[📏 Distance Calculator]
    end
    
    %% Outputs
    Dist --> TTS[🗣️ Spoken Voice Alerts]
    Core --> DB[(🗄️ SQLite History Log)]

    %% Styling
    style Cam fill:#00D4FF15,stroke:#00D4FF,stroke-width:2px
    style Mic fill:#00D4FF15,stroke:#00D4FF,stroke-width:2px
    style Core fill:#7B2FFF15,stroke:#7B2FFF,stroke-width:2px
    style YOLO fill:#FF6B3515,stroke:#FF6B35,stroke-width:2px
    style TTS fill:#00FF8815,stroke:#00FF88,stroke-width:2px
    style DB fill:#FF336615,stroke:#FF3366,stroke-width:2px
```

### How it Works (Simply Explained):
1.  **Input:** The app captures video from your webcam and listens for voice triggers from your microphone.
2.  **Processing:** A background thread processes the images using a local **YOLOv8** AI model. It calculates the distance of objects and identifies path obstacles.
3.  **Output:** Announcements are spoken using offline text-to-speech (TTS) and logged locally in a thread-safe SQLite history database.

---

## 📖 Jargon Buster: Complex Things Explained Simply

*   **Object Detector (YOLOv8m):** Think of this as a local, pre-trained AI "brain" that acts like a human eye to recognize common everyday shapes.
*   **Distance Estimation (Pinhole Model):** The app calculates how far away an object is by comparing its size on the screen with its real-world dimensions. If an object appears small, the app calculates that it is far away.
*   **Virtual Environment (`venv`):** An isolated sandbox on your computer. It keeps the libraries needed for this project organized so they do not conflict with other software on your PC.
*   **Executable (`.exe`):** A standalone program that packages all the code and AI models together. This lets you run the app on other Windows computers with a single click—no Python installation required.

---

## 🛠️ System Requirements

*   **Operating System:** Windows 10 or 11 (64-bit)
*   **Processor:** Intel Core i5/i7 or AMD Ryzen 5/7 (Dual-core minimum, Quad-core recommended)
*   **Memory (RAM):** 8 GB recommended (4 GB minimum)
*   **Webcam:** Standard built-in webcam or external USB camera
*   **Microphone:** Standard built-in or USB microphone (required for voice commands)
*   **Graphics (GPU):** Optional (Supports NVIDIA CUDA for accelerated AI inference)

---

## 🚀 Easy Installation & Setup

### 1. Setup Python Virtual Environment
Navigate to the project root directory in PowerShell or your Command Prompt, then run:
```powershell
# Create an isolated environment
python -m venv venv

# Activate the environment
.\venv\Scripts\activate
```

### 2. Install Dependencies
Run the command below to install PySide6, PyTorch, OpenCV, and all other required packages:
```powershell
pip install -r requirements.txt
```

> [!NOTE]  
> **Microphone Setup (PyAudio):** If the PyAudio installation fails on Windows, install it using the helper tool `pipwin`:
> ```powershell
> pip install pipwin
> pipwin install pyaudio
> ```
> Alternatively, download the matching pre-compiled installer wheel from [Gohlke's Python Libraries](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio) and install it manually using `pip install PyAudio-xxx.whl`.

### 3. Run the Application
Start the assistant by running:
```powershell
python main.py
```
*Note: On the first launch, VisionMate AI will automatically download the YOLOv8m neural network weights (~50 MB) to the `models/` directory. This is a one-time download.*

---

## 🎙️ Spoken Voice Commands

Speak these command phrases clearly into your microphone to control the app hands-free:

*   **🔍 Ask for a Description:**  
    *   *Say:* `"what is in front of me"`, `"describe surroundings"`, `"what do you see"`, or `"describe"`  
    *   *Action:* The app scans the room and speaks a description of what is around you (e.g., *"There is a person ahead and a chair to the left"*).
*   **🚨 Switch Modes:**  
    *   *Say:* `"enable obstacle mode"`, `"obstacle mode"`, or `"navigation mode"`  
    *   *Action:* Focuses alerts only on hazards in your direct path (like chairs, stairs, or cars).
    *   *Say:* `"enable detection mode"`, `"object mode"`, or `"detection mode"`  
    *   *Action:* Resets the assistant to identify all 80 common object classes.
*   **🛑 Control Speech and Screen:**  
    *   *Say:* `"stop"`, `"pause"`, `"quiet"`, or `"silence"`  
    *   *Action:* Instantly mutes the current spoken announcements.
    *   *Say:* `"help"`, `"commands"`, or `"what can you do"`  
    *   *Action:* Speaks aloud a quick guide of valid verbal commands.
    *   *Say:* `"show history"`, `"detection history"`, or `"log"`  
    *   *Action:* Swaps the desktop view to show the logs table of previous scans.

---

## 🗂️ Project Structure

*   `main.py` — The entry point to start the application.
*   `requirements.txt` — The list of Python libraries needed to run the app.
*   `build.py` — A packaging script to build the app into a standalone Windows executable.
*   `config/settings.py` — Settings file containing configurations for camera, speech rates, and AI thresholds.
*   `ui/` — Desktop interface code (window layout, styles, settings forms, and history views).
*   `ai/` — Background webcam capturing threads and the local YOLOv8 AI detector.
*   `voice/` — Speech recognition and offline text-to-speech output handlers.
*   `database/` — Thread-safe SQLite storage helper that logs previous detections.
*   `utils/` — Helper files for camera checks, frame adjustments, and formatting.
*   `assets/` — Folder containing captured frames and the interface screenshot.

---

## ⚙️ Configuration Guide

Key properties in [config/settings.py](file:///d:/VisionMateAI/config/settings.py) that you can tweak to customize your setup:

*   `CAMERA_INDEX`: The device ID of your camera (usually `0` for internal laptop cameras, `1` or `2` for USB webcams).
*   `YOLO_CONFIDENCE_THRESHOLD`: The certainty percentage (default `0.65` or 65%) needed before the assistant announces an object.
*   `FRAME_SKIP`: Runs inference on every $N$-th frame (default `2`) to save computer processing power.
*   `TTS_RATE`: Spoken words-per-minute speed of the voice assistant (default `185`).
*   `ANNOUNCEMENT_COOLDOWN`: The delay in seconds (default `3.0`) before repeating the announcement of the same object.

---

## 📦 Creating a Windows Executable (.exe)

To bundle the application into a standalone Windows program that can be run on other computers without installing Python:
1.  Open your terminal and install the packaging utility:
    ```powershell
    pip install pyinstaller
    ```
2.  Run the build script:
    ```powershell
    python build.py
    ```
3.  Find your portable program at: `dist/VisionMateAI/VisionMateAI.exe`.

---

## 🔧 Simple Troubleshooting Guide

### 📹 Screen is black / camera not showing
*   **Cause:** The app is looking at the wrong camera port index.
*   **Solution:** Open [config/settings.py](file:///d:/VisionMateAI/config/settings.py) and change `CAMERA_INDEX` (usually from `0` to `1` or `2`).

### 🧠 App hangs or fails to download the AI model
*   **Cause:** Internet connection was interrupted during the first startup.
*   **Solution:** Manually download the model file from [this link](https://github.com/ultralytics/assets/releases/download/v8.0.0/yolov8m.pt) and place it inside the `models/` folder.

### 🎙️ The voice assistant won't listen to commands
*   **Cause:** Microphone is disabled in Windows privacy settings, or not selected.
*   **Solution:** Make sure your microphone is plugged in, set as the default device in Windows, and that "Desktop apps are allowed to access your microphone" is checked in your system settings.

### 🐌 The application feed is laggy or slow
*   **Cause:** The AI model is heavy for your computer's CPU.
*   **Solution:** Open [config/settings.py](file:///d:/VisionMateAI/config/settings.py) and increase the `FRAME_SKIP` value to `3` or `4` (this processes every 3rd or 4th frame, saving CPU power). Alternatively, if you have an NVIDIA GPU, set `YOLO_DEVICE = "cuda"`.

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for more details.

---
*Built with ❤️ for accessibility — VisionMate AI v1.0.0*
