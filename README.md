<h1 align="center">Face Recognition & Drive Monitor</h1>

<p align="center">
  <b>A desktop app that registers faces from a webcam, recognises them in real time, logs attendance, and sounds an alarm when a driver stops moving.</b>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/python-3.10%20%7C%203.11-blue.svg" alt="Python 3.10 | 3.11">
  <img src="https://img.shields.io/badge/OpenCV-4.x-5c3ee8.svg" alt="OpenCV">
  <img src="https://img.shields.io/badge/face__recognition-dlib-orange.svg" alt="face_recognition">
  <img src="https://img.shields.io/badge/GUI-Tkinter-informational.svg" alt="Tkinter">
</p>

<p align="center">
  <a href="README.ar.md">اقرأ بالعربية</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#contributing">Contributing</a> ·
  <a href="#credits">Credits</a>
</p>

---

This project started as a **Soft Computing course project** at our faculty. The **SignConnect** team is releasing it as open source so that students can read it, run it, learn from it and build on it for their own course work.

**The project was built mainly by [Karim Abdelaziz](#credits).**

## Features

| Button | What it does |
|---|---|
| **Train (Register Face)** | Asks for a name, opens the webcam, and saves up to 10 face captures (`c` to capture, `q` to finish). It stores the 128-number face encodings in `face_images/<name>_encodings.pkl`. |
| **Detect (Recognize Face)** | Opens the webcam, finds every face in the frame, compares it with the registered faces and shows the name and a confidence score. Each recognition is written to `attendance_log.txt`. |
| **List Faces** | Shows the registered people and how many captures each one has. |
| **Delete Face** | Removes all images and encodings of one person. |
| **Drive Mode** | Tracks the driver's face with a Haar Cascade. If the face does not move more than 10 px for 5 seconds, it plays `alarm.wav` and shows a warning on screen. |

## Quick start

> `face_recognition` depends on **dlib**, which needs a C++ compiler to build. Python **3.10 or 3.11** is the easiest choice.

```bash
git clone https://github.com/SignConnect-EG/Face-Recognition-Drive-Monitor.git
cd Face-Recognition-Drive-Monitor

python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

### Installing dlib

- **Windows:** install [CMake](https://cmake.org/download/) and the *Desktop development with C++* workload from [Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/), then run `pip install -r requirements.txt` again. If that fails, `pip install dlib-bin` installs a prebuilt dlib; then run `pip install face_recognition --no-deps` and `pip install face_recognition_models`.
- **Linux:** `sudo apt install build-essential cmake python3-dev`, then install the requirements.
- **macOS:** `brew install cmake`, then install the requirements.
- **Conda:** `conda install -c conda-forge dlib` works on all three.

## How it works

```
             ┌──────────── Train ────────────┐
 webcam ───► │ face_recognition.face_encodings│ ──► face_images/<name>_encodings.pkl
             └────────────────────────────────┘
                                                        │
             ┌──────────── Detect ───────────┐          ▼
 webcam ───► │ face_locations + face_encodings│ ──► compare_faces (tolerance 0.6)
             └────────────────────────────────┘          │
                                                        ▼
                                  name + confidence on screen, line in attendance_log.txt

             ┌────────── Drive Mode ─────────┐
 webcam ───► │ Haar Cascade face detection    │ ──► face moved < 10 px for 5 s ? ──► alarm.wav
             └────────────────────────────────┘
```

- **Recognition** uses the [`face_recognition`](https://github.com/ageitgey/face_recognition) library, which is built on dlib's deep metric-learning model. Every face becomes a 128-number vector (an *encoding*). Two faces are treated as the same person when the distance between their vectors is at most `0.6`. The confidence shown on screen is `(1 − distance) × 100`.
- **Drive Mode** uses OpenCV's `haarcascade_frontalface_default.xml`. It is much faster than the deep model, which matters for a loop that has to run on every frame. It measures how far the top-left corner of the face box moved since the last frame.

### Settings you can change

All of them are in [`app.py`](app.py):

| Setting | Where | Default |
|---|---|---|
| Images per person | `max_images` in `train_face` | `10` |
| Match tolerance | `tolerance=` in `detect_face` | `0.6` (lower is stricter) |
| Movement threshold | `movement_threshold` in `drive_mode` | `10` px |
| Time before alarm | `no_movement_duration` in `drive_mode` | `5` s |
| Camera index | `open_camera(index=0)` | `0`, then `1` |

## Project structure

```
.
├── app.py              # The whole application (Tkinter GUI + OpenCV + face_recognition)
├── alarm.wav           # Sound played by Drive Mode
├── face_images/        # Created at runtime: captured images and *_encodings.pkl (git-ignored)
├── requirements.txt
├── README.md / README.ar.md
├── CONTRIBUTING.md
└── LICENSE
```

`attendance_log.txt` is created at runtime and is git-ignored.

## Privacy

Face images and encodings are **biometric data**. They stay on your machine in `face_images/`, and `.gitignore` keeps them, and the attendance log, out of git. Only register people who agreed to it, and never commit or share their data.

## Limitations

- Drive Mode detects a face that does not move. It does **not** detect closed eyes or yawning, so it is a demo and not a safety system.
- Encodings are saved with `pickle`. Only load `.pkl` files that you created yourself.
- The app checks `cv2.waitKey` in a loop, so the main window does not respond while a camera window is open. Press `q` in the camera window to return.
- Recognition slows down on large frames because `face_locations` runs on the full image.

## Ideas for future work

Good first contributions for students:

- Eye aspect ratio (EAR) with dlib or MediaPipe landmarks, to detect drowsiness in Drive Mode
- Resize frames before recognition to raise the FPS
- Save attendance as CSV (name, date, time) and count each person once per session
- Run the camera loops in a thread so the GUI stays responsive
- Replace `pickle` with `numpy.save` or JSON
- A settings window for tolerance, threshold and camera index

## Contributing

Contributions are welcome, especially from students. Read [CONTRIBUTING.md](CONTRIBUTING.md), then open an issue or a pull request.

## Credits

- **Karim Abdelaziz**: main developer. He designed and built the application.
- **The SignConnect team**: review, documentation and open-source release.

Built with [OpenCV](https://opencv.org), [face_recognition](https://github.com/ageitgey/face_recognition) / [dlib](http://dlib.net), [pygame](https://www.pygame.org) and Tkinter.

## Contact

- **SignConnect team:** [info@signconnect.digital](mailto:info@signconnect.digital)
- Website: [signconnect.digital](https://signconnect.digital)
- Questions and bugs: [open an issue](../../issues)

## License

Released under the [MIT License](LICENSE).
