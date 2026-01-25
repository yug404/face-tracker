import cv2
import serial
import time

# ---------- SERIAL ----------
# Windows: 'COM3'
# Linux/Mac: '/dev/ttyACM0' or '/dev/ttyUSB0'
ser = serial.Serial('/dev/tty.usbmodem1101', 9600)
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
        break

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
