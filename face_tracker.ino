#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver();

#define PAN_CHANNEL   0
#define TILT_CHANNEL  1

// Pulse length limits for your servos (calibrate!);l
#define SERVO_MIN  150  // ~0°
#define SERVO_MAX  600  // ~180°

int panAngle  = 90;
int tiltAngle = 90;

void setup() {
  Serial.begin(9600);

  pwm.begin();
  pwm.setPWMFreq(50);  // 50 Hz for servos
  delay(10);

  setServoAngle(PAN_CHANNEL, panAngle);
  setServoAngle(TILT_CHANNEL, tiltAngle);
}

void loop() {
  if (Serial.available() > 0) {

    panAngle  = Serial.parseInt();
    tiltAngle = Serial.parseInt();

    panAngle  = constrain(panAngle,  0, 180);
    tiltAngle = constrain(tiltAngle, 30, 150);

    setServoAngle(PAN_CHANNEL, panAngle);
    setServoAngle(TILT_CHANNEL, tiltAngle);
  }
}

// ---------- FUNCTION ----------
void setServoAngle(uint8_t channel, int angle) {
  int pulse = map(angle, 0, 180, SERVO_MIN, SERVO_MAX);
  pwm.setPWM(channel, 0, pulse);
}
