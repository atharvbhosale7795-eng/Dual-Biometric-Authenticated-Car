#include <Adafruit_Fingerprint.h>
#include <SoftwareSerial.h>

SoftwareSerial mySerial(2, 3); // TX, RX for fingerprint sensor

Adafruit_Fingerprint finger = Adafruit_Fingerprint(&mySerial);

void setup() {
  Serial.begin(9600);
  Serial.println("Fingerprint Enrollment System");

  finger.begin(57600);

  if (finger.verifyPassword()) {
    Serial.println("Fingerprint sensor found!");
  } else {
    Serial.println("Fingerprint sensor NOT found. Check wiring.");
    while (1);
  }
}

void loop() {
  Serial.println("Enter an ID (1-127) for the fingerprint:");
  while (Serial.available() == 0); // Wait for user input

  int id = Serial.parseInt(); // Read the entered ID

  if (id < 1 || id > 127) {
    Serial.println("Invalid ID! Must be between 1-127.");
    return;
  }

  Serial.print("Enrolling fingerprint ID: ");
  Serial.println(id);

  if (enrollFingerprint(id)) {
    Serial.println("Fingerprint successfully enrolled!");
  } else {
    Serial.println("Failed to enroll fingerprint. Try again.");
  }
}

bool enrollFingerprint(int id) {
  int p;
  Serial.println("Place your finger on the sensor...");
  while ((p = finger.getImage()) != FINGERPRINT_OK);

  p = finger.image2Tz(1);
  if (p != FINGERPRINT_OK) return false;

  Serial.println("Remove your finger.");
  delay(2000);
  Serial.println("Place the same finger again...");

  while ((p = finger.getImage()) != FINGERPRINT_OK);

  p = finger.image2Tz(2);
  if (p != FINGERPRINT_OK) return false;

  p = finger.createModel();
  if (p != FINGERPRINT_OK) return false;

  p = finger.storeModel(id);
  if (p == FINGERPRINT_OK) return true;

  return false;
}
