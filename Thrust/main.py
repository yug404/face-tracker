import argparse
import math
import cv2
import serial
import time

from serial.tools import list_ports


def choose_port():
    ports = [p for p in list_ports.comports()
             if p.device.lower().startswith(("/dev/cu.usb", "/dev/cu.wch", "/dev/cu.slab"))]
    if not ports:
        print("No USB board found. Starting in camera-only mode.")
        return None
    if len(ports) == 1 and "arduino" in str(ports[0]).lower():
        return ports[0].device
    print("Select the USB port for your Arduino:")
    for number, port in enumerate(ports, 1):
        print(f"  {number}. {port.device} ({port.description})")
    selection = input("Port number (Enter to cancel): ").strip()
    if not selection.isdecimal() or not 1 <= int(selection) <= len(ports):
        raise SystemExit("No port selected.")
    return ports[int(selection) - 1].device


class FaceTracker:
    """Associate nearby detections for up to one second after a missed frame."""

    def __init__(self):
        self.box = None
        self.last_seen = 0.0

    def select(self, detections, now):
        faces = [tuple(map(int, box)) for box in detections]
        if now - self.last_seen > 1.0:
            self.box = None
        if not faces:
            return None

        if self.box is None:
            match = max(faces, key=lambda box: box[2] * box[3])
        else:
            x, y, width, height = self.box
            candidates = []
            for box in faces:
                bx, by, bw, bh = box
                scale = math.sqrt(bw * bh / (width * height))
                distance = math.hypot((bx + bw / 2 - x - width / 2) / width,
                                      (by + bh / 2 - y - height / 2) / height)
                if 0.6 <= scale <= 1.65 and distance <= 0.85:
                    candidates.append((distance + abs(math.log(scale)), box))
            if not candidates:
                return None
            match = min(candidates)[1]
        self.box = match
        self.last_seen = now
        return match


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--camera-only", action="store_true", help="Use the webcam without opening a serial port")
    args = parser.parse_args()
    port = None if args.camera_only else choose_port()
    ser = None
    if port:
        try:
            ser = serial.Serial(port, 9600, write_timeout=2)
        except serial.SerialException as error:
            raise SystemExit(f"Could not open {port}. Close Arduino Serial Monitor and try again. {error}")
    try:
        if ser is not None:
            time.sleep(2)
        run_camera(ser)
    finally:
        if ser is not None:
            ser.close()


def run_camera(ser):
    cap = cv2.VideoCapture(0)
    try:
        cap.set(3, 320)  # width
        cap.set(4, 240)  # height

        # ---------- FACE DETECTOR ----------
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )

        # ---------- STATE ----------
        tracker = FaceTracker()
        prev_pan = 90
        prev_tilt = 90

        while True:
            ret, frame = cap.read()
            if not ret:
                raise SystemExit("No camera frame. Allow camera access for Terminal in System Settings and run again.")

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)

            h, w = frame.shape[:2]

            face = tracker.select(faces, time.monotonic())
            if face is not None:
                x, y, fw, fh = face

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
                if ser is not None:
                    ser.write(f"{pan},{tilt}\n".encode())

                # debug overlay
                cv2.rectangle(frame, (x, y), (x + fw, y + fh), (0, 255, 0), 2)
                cv2.circle(frame, (cx, cy), 4, (0, 0, 255), -1)

            cv2.imshow("Face Tracker", frame)

            if cv2.waitKey(1) & 0xFF == 27:  # ESC to quit
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
