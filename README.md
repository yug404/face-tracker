# Face tracker

A Mac webcam detects the largest face in view. The Mac sends pan and tilt angles over USB to an Arduino driving two servos through a PCA9685 controller.

## Set up on macOS

With Python 3.11 installed, open Terminal in this repository and run these commands once:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

If the board needs its firmware, open `face_tracker/face_tracker.ino` in Arduino IDE, install the Adafruit PWM Servo Driver Library and its dependencies, select the board and port, and upload. Close Serial Monitor afterward.

## Run

Connect the Arduino with a USB data cable and double-click **Run Face Tracker.command** in Finder. Select the Arduino port if prompted and allow Terminal to use the camera. Press **Esc** in the Face Tracker window to quit.
