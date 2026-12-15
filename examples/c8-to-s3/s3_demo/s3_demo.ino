// Arduino-ESP32 3.x. Commands are single ASCII bytes at 115200 8N1.
#include <Arduino.h>

constexpr int DBG_TX = 17;
constexpr int DBG_RX = 18;
constexpr int KEY1 = 4;
constexpr int KEY2 = 5;
constexpr int LED_EN = 6;
constexpr int PWM_A = 7;
constexpr int PWM_B = 15;

void setup() {
  Serial1.begin(115200, SERIAL_8N1, DBG_RX, DBG_TX);
  pinMode(KEY1, INPUT_PULLUP);
  pinMode(KEY2, INPUT_PULLUP);
  pinMode(LED_EN, OUTPUT);
  digitalWrite(LED_EN, LOW);
  if (!ledcAttach(PWM_A, 1000, 8) || !ledcAttach(PWM_B, 1000, 8)) {
    Serial1.println("PWM INIT FAIL");
    while (true) delay(1000);
  }
  ledcWrite(PWM_A, 64);
  ledcWrite(PWM_B, 192);
}

void loop() {
  if (!Serial1.available()) return;
  switch (Serial1.read()) {
    case '?':
      Serial1.printf("KEY1=%d KEY2=%d\r\n", digitalRead(KEY1), digitalRead(KEY2));
      break;
    case '0':
      digitalWrite(LED_EN, LOW);
      Serial1.println("OFF");
      break;
    case '1':
      digitalWrite(LED_EN, HIGH);
      Serial1.println("ON");
      break;
    case 'S':
      ledcWrite(PWM_A, 192);
      ledcWrite(PWM_B, 64);
      Serial1.println("SWAPPED");
      break;
  }
}
