# Face tracker

A Mac webcam initially selects the largest face and follows nearby detections of similar size. The Mac sends pan and tilt angles over USB to an Arduino driving two servos through a PCA9685 controller.

## Set up on macOS

With Python 3.11 installed, open Terminal in this repository and run these commands once:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

If the board needs its firmware, open `face_tracker/face_tracker.ino` in Arduino IDE, install the Adafruit PWM Servo Driver Library and its dependencies, select the board and port, and upload. Close Serial Monitor afterward.

## Run

Connect the Arduino with a USB data cable and double-click **Run Face Tracker.command** in Finder. Select the Arduino port if prompted and allow Terminal to use the camera. Press **Esc** in the Face Tracker window to quit.

Double-click **Run Camera Only.command** to use just the webcam, even with a board connected. The regular launcher also falls back to the webcam when it finds no USB serial port.

If the selected face disappears, the tracker pauses servo updates. It can resume tracking a nearby face within one second. After that it selects the largest visible face again. This uses position and size, so overlapping faces can still swap.
