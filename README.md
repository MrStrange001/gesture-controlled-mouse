# 🖱️ Gesture Controlled Virtual Mouse

A **virtual mouse system** that uses **hand gestures** detected via a webcam to control the mouse cursor, clicks, scrolling, and drag-and-drop — all without touching a physical mouse. Built with **Python**, **MediaPipe**, **OpenCV**, and **PyAutoGUI**.

---

## ✨ Features

- 🎥 **Hand Tracking** with MediaPipe  
- 🖐️ **Cursor Movement** using an open palm (5 fingers)  
- ✊ **Idle States** → fist or stationary palm  
- 👆 **Left Click** → index finger tap (palm) / raise index (fist)  
- ✌️ **Right Click** → middle finger tap (palm) / raise middle (fist)  
- 🖱️ **Drag-and-Drop** → long left click support  
- 📜 **Scrolling (planned/optional)** → fist + two fingers up (scroll down), three fingers up (scroll up)  
- 🚀 **Smooth & Responsive** cursor movement with acceleration  

---

## 📦 Installation

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/gesture-controlled-mouse.git
cd gesture-controlled-mouse
```

### 2. Create a Virtual Environment (Optional but Recommended)
```bash
python -m venv venv
source venv/bin/activate   # On Mac/Linux
venv\Scripts\activate      # On Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

*(If you don’t have a `requirements.txt`, install manually:)*  
```bash
pip install opencv-python mediapipe pyautogui numpy
```

---

## ▶️ Run Locally

Run the project with:  
```bash
python gesture_mouse.py
```

- Press **`q`** in the OpenCV window to exit.  
- Ensure your webcam is enabled and lighting is good for accurate tracking.  

---

## 📖 How It Works

1. **MediaPipe** detects hand landmarks in real-time.  
2. **OpenCV** processes video frames and identifies gestures.  
3. **PyAutoGUI** maps gestures to OS-level mouse events.  
4. The system allows **full navigation without a physical mouse**.  

---

## 🛠️ Tech Stack

- **Python**  
- **MediaPipe** – hand tracking  
- **OpenCV** – video processing  
- **PyAutoGUI** – mouse control  

---

## 🤝 Contributing

1. Fork the repo  
2. Create a new branch (`feature-xyz`)  
3. Commit your changes  
4. Push to your fork  
5. Open a Pull Request 🚀  

---

## 📜 License

This project is licensed under the MIT License – feel free to use and modify.  
