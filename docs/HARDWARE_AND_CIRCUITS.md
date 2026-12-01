# Hardware & Circuit Documentation

This document details the hardware specifications, microcontroller pinouts, circuit connections, and power regulation described in Chapter 2 and Chapter 3 of the project report.

---

## 1. Arduino UNO (Lock System Controller)

- **Microcontroller:** ATmega328P
- **Operating Voltage:** 5V
- **Recommended Input Voltage:** 7–12V
- **Digital I/O Pins:** 14 (6 PWM outputs: `3, 5, 6, 9, 11`)
- **Analog Input Pins:** 6 (`A0–A5`)
- **Clock Speed:** 16 MHz
- **Programming Interface:** USB Type-B via Arduino IDE (C/C++)

### Pin Usage in Lock System

| Pin | Function in Project |
|---|---|
| Digital Pin `2` | `SoftwareSerial` RX (to Fingerprint Sensor) |
| Digital Pin `3` | `SoftwareSerial` TX (to Fingerprint Sensor) |
| Digital Pin `4` | `RELAY_PIN` output controlling the 5V single-channel relay module |
| `A4 (SDA)`, `A5 (SCA)` | TWI/I2C interface (for 16x2 I2C LCD screen shown in lock circuit) |
| `5V`, `GND` | Power supply to Fingerprint Sensor and Relay Module |

---

## 2. ESP32 (Ignition System Controller)

- **Processor:** Dual-core Tensilica Xtensa LX6 (up to 240 MHz)
- **Memory:** 520 KB SRAM, 4 MB external Flash
- **Connectivity:** Wi-Fi (`802.11 b/g/n`), Bluetooth v4.2
- **GPIO Pins:** 34 (PWM, ADC, DAC, SPI, I2C, UART)
- **Operating Voltage:** 3.3V

### Pin Usage in Ignition System

| ESP32 GPIO | Connected To | Purpose |
|---|---|---|
| `GPIO 14` | L298N `IN1` | Motor forward / ignition ON (`HIGH` on `'F'`, `LOW` on `'S'`) |
| `GPIO 12` | L298N `IN2` | Motor direction control (`LOW`) |
| `UART0 (USB)` | Host PC (`115200` baud) | Receives `'F'` (ON) and `'S'` (OFF) commands from Python script |

---

## 3. Fingerprint Sensor (R307 / GT-521F52)

| Parameter | Specification |
|---|---|
| Sensor Type | Optical sensor (high-resolution fingerprint capture) |
| Storage Capacity | Up to 1000 fingerprint templates (model dependent; code indexes `1–127`) |
| Accuracy | FRR `< 1%`, FAR `< 0.001%` |
| Interface | UART Serial (`57600` baud) |
| Template Matching | Built-in DSP for capture, search, delete, and match |
| Enrollment Time | `< 1 second` |
| Verification Time | `< 0.5 seconds` (total end-to-end ~1.8 s) |
| Power Supply | 3.3V to 6V (powered via Arduino 5V pin) |
| Feedback | Integrated LED ring |

---

## 4. Actuators & Power Regulation

- **5V Single-Channel Relay Module:** Isolates Arduino logic-level signals from higher-current lock/ignition loads. Energized `LOW` for `ACCESS_DELAY` (`5000 ms`) when a valid fingerprint is detected.
- **L298N Motor Driver & 5V DC Motor:** Represents the car's ignition circuit in the hardware prototype, driven by the ESP32 upon successful facial recognition.
- **12V DC Power Supply & AMS1117 Regulator:** Simulates the vehicle's 12V battery (e.g., 12V 2A adapter) stepped down via an **AMS1117** voltage regulator to stable `5V` and `3.3V` rails with decoupling capacitors for noise reduction.
