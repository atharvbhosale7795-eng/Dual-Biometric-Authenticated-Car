#define IN1 14 // Update with your wiring
#define IN2 12

void setup() {
  Serial.begin(115200);
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
}

void loop() {
  if (Serial.available()) {
    char cmd = Serial.read();

    if (cmd == 'F') {
      digitalWrite(IN1, HIGH);
      digitalWrite(IN2, LOW);
    } else if (cmd == 'S') {
      digitalWrite(IN1, LOW);
      digitalWrite(IN2, LOW);
    }
  }
}
