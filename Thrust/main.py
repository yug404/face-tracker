import cv2
import serial
import time

from serial.tools import list_ports


def choose_port():
    ports = [p for p in list_ports.comports()
             if p.device.lower().startswith(("/dev/cu.usb", "/dev/cu.wch", "/dev/cu.slab"))]
    if not ports:
        raise SystemExit("No Arduino USB port found. Plug in the board with a data cable and run again.")
    if len(ports) == 1 and "arduino" in str(ports[0]).lower():
        return ports[0].device
    print("Select the USB port for your Arduino:")
    for number, port in enumerate(ports, 1):
        print(f"  {number}. {port.device} ({port.description})")
    selection = input("Port number (Enter to cancel): ").strip()
    if not selection.isdecimal() or not 1 <= int(selection) <= len(ports):
        raise SystemExit("No port selected.")
    return ports[int(selection) - 1].device


port = choose_port()
try:
    ser = serial.Serial(port, 9600, write_timeout=2)
except serial.SerialException as error:
    raise SystemExit(f"Could not open {port}. Close Arduino Serial Monitor and try again. {error}")
time.sleep(2)  # allow Arduino reset

# ---------- CAMERA ----------
cap = cv2.VideoCapture(0)
cap.set(3, 320)  # width
cap.set(4, 240)  # height

# ---------- FACE DETECTOR ----------
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)

# ---------- STATE ----------
prev_pan = 90
prev_tilt = 90

while True:
    ret, frame = cap.read()
    if not ret:
        raise SystemExit("No camera frame. Allow camera access for Terminal in System Settings and run again.")

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    h, w = frame.shape[:2]

    if len(faces) > 0:
        # choose largest face
        faces = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)
        x, y, fw, fh = faces[0]

        # face point (aim slightly below center)
        cx = x + fw // 2
        cy = y + int(0.6 * fh)

        # map pixels → servo angles
        pan = int((cx / w) * 180)
        tilt = int((cy / h) * 180)

        # smoothing (critical)
        pan = int(0.7 * prev_pan + 0.3 * pan)
        tilt = int(0.7 * prev_tilt + 0.3 * tilt)

        prev_pan = pan
        prev_tilt = tilt

        # send to Arduino
        ser.write(f"{pan},{tilt}\n".encode())

        # debug overlay
        cv2.rectangle(frame, (x, y), (x + fw, y + fh), (0, 255, 0), 2)
        cv2.circle(frame, (cx, cy), 4, (0, 0, 255), -1)

    cv2.imshow("Face Tracker", frame)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC to quit
        break

cap.release()
cv2.destroyAllWindows()
ser.close()
