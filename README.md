# Dual Biometric Authenticated Car

A two-layer automotive security system combining **fingerprint authentication** (for door access control) and **real-time facial recognition** (for vehicle ignition control).

> **Academic Project**: Minor / Capstone Project submitted in partial fulfillment of the requirements for the Diploma in Electronics and Communication Engineering, School of Polytechnic, **Lovely Professional University (LPU), Phagwara, Punjab** (May 2025).

---

## Table of Contents

- [Abstract](#abstract)
- [System Architecture & Working Flow](#system-architecture--working-flow)
- [Repository Structure (Code Arrangement)](#repository-structure-code-arrangement)
- [Hardware Components](#hardware-components)
- [Software & Libraries](#software--libraries)
- [Setup & Usage](#setup--usage)
  - [1. Fingerprint Enrollment & Door Lock (Arduino UNO)](#1-fingerprint-enrollment--door-lock-arduino-uno)
  - [2. Ignition Motor Controller (ESP32)](#2-ignition-motor-controller-esp32)
  - [3. Facial Recognition Host (Python)](#3-facial-recognition-host-python)
- [Experimental Results](#experimental-results)
- [Applications](#applications)
- [Limitations & Future Scope](#limitations--future-scope)
- [Project Team & Mentors](#project-team--mentors)
- [References](#references)

---

## Abstract

Traditional vehicle security systems—such as mechanical keys, RFID tags, or single-factor remote keyless entry—are vulnerable to theft, duplication, or spoofing. This project implements a **Dual Biometric Authentication System for Cars** that grants vehicle access and ignition control only after verifying two distinct biometric traits:

1. **Layer 1 — Door Unlock (Fingerprint Recognition):** An optical fingerprint sensor (R307 / GT-521F52) interfaced with an **Arduino UNO** verifies the user's fingerprint and triggers a **5V relay module** to unlock the car door.
2. **Layer 2 — Ignition Control (Facial Recognition):** A camera module (USB Webcam / DroidCam / ESP32-CAM) connected to a processing unit runs real-time face detection and matching using OpenCV and `face_recognition`. Upon verifying an authorized face, a serial command (`F`) is sent to an **ESP32**, which drives an **L298N motor driver** (or relay) to activate the vehicle's ignition circuit (represented by a DC motor in the prototype).

---

## System Architecture & Working Flow

```mermaid
flowchart TD
    A[Vehicle User] --> B[Dual Biometric Interface]
    B --> C[Layer 1: Fingerprint Recognition Module - Door]
    B --> D[Layer 2: Facial Recognition Module - Dashboard]
    C --> E[Arduino UNO Microcontroller]
    E -->|Match Verified| F[5V Relay Module -> Door Lock Control / Solenoid]
    F --> G[Door Unlocked -> Proceed to Ignition]
    D --> H[Python OpenCV / face_recognition]
    H -->|Authorized Face 'F'| I[ESP32 Controller]
    I --> J[L298N / Relay -> Car Ignition DC Motor ON]
    H -->|Unauthorized / No Face 'S'| K[Ignition Remains OFF]
```

1. **Step 1 (Door Access):** The user places a finger on the fingerprint sensor. The Arduino UNO checks the template against enrolled IDs (`1–127`). If matched, `RELAY_PIN` (Pin 4) activates for `5000 ms` (`ACCESS_DELAY`) to unlock the door.
2. **Step 2 (Ignition Activation):** Once inside, the Python facial recognition system captures video from DroidCam (with automatic fallback to the local webcam `0`), compares detected faces against the enrolled face (`tolerance=0.6`), and sends `'F'` (Forward/Ignition ON) or `'S'` (Stop/Ignition OFF) over serial (`115200` baud) to the ESP32.
3. **Step 3 (Fail-Safe):** If either biometric check fails, further access or ignition is denied.

---

## Repository Structure (Code Arrangement)

```text
dual-biometric-authenticated-car/
├── README.md                                  # Project overview, setup guide, and architecture
├── .gitignore                                 # Excludes face captures, Python cache, and IDE files
├── arduino/
│   ├── fingerprint_enroll/
│   │   └── fingerprint_enroll.ino             # Enroll fingerprint templates (IDs 1–127) via Serial Monitor
│   └── fingerprint_lock/
│       └── fingerprint_lock.ino               # Verify fingerprint and trigger door lock relay (Pin 4)
├── esp32/
│   └── ignition_motor_control/
│       └── ignition_motor_control.ino         # Receive 'F'/'S' over Serial (115200) to drive L298N (IN1=14, IN2=12)
├── python/
│   ├── face_recognition_ignition.py           # Face enrollment, live recognition, and ESP32 serial control
│   └── requirements.txt                       # Python dependencies (opencv-python, pyserial, face_recognition, numpy)
└── docs/
    ├── HARDWARE_AND_CIRCUITS.md               # Pinouts, component specs, power regulation, and circuit descriptions
    └── PROJECT_REPORT_SUMMARY.md              # Full academic summary, results, limitations, and references
```

---

## Hardware Components

| Component | Role in System | Key Specs / Notes |
|---|---|---|
| **Arduino UNO** (ATmega328P) | Door lock controller & fingerprint interface | 5V operating voltage, 16 MHz, SoftwareSerial on Pins `2, 3`, Relay on Pin `4` |
| **ESP32** (ESP-WROOM-32) | Ignition motor controller | Dual-core Tensilica LX6, 3.3V logic, Serial `115200` baud, L298N control on GPIO `14` & `12` |
| **Fingerprint Sensor** (R307 / GT-521F52) | Layer 1 biometric capture & matching | Optical sensor, UART (`57600` baud), up to 1000 templates, FRR < 1%, FAR < 0.001% |
| **Camera Module** | Layer 2 facial image capture | USB Webcam / Laptop Camera / DroidCam IP stream |
| **5V Single-Channel Relay** | Door lock actuator isolation | Triggered LOW by Arduino Pin `4` |
| **L298N Motor Driver & DC Motor** | Simulates vehicle ignition circuit | Driven by ESP32 GPIO `14` (`IN1`) and GPIO `12` (`IN2`) |
| **16x2 LCD Display (I2C)** | Status display in lock circuit | Connected to Arduino UNO in lock circuit prototype |
| **12V DC Power Supply & AMS1117** | Power source & voltage regulation | 12V DC adapter / car battery regulated to 5V & 3.3V with decoupling capacitors |

For full pinout tables and circuit details, see [docs/HARDWARE_AND_CIRCUITS.md](docs/HARDWARE_AND_CIRCUITS.md).

---

## Software & Libraries

- **Arduino IDE** (C/C++) with `Adafruit_Fingerprint` and `SoftwareSerial` libraries
- **Python 3** with:
  - `opencv-python` (`cv2`)
  - `face_recognition`
  - `pyserial` (`serial`)
  - `numpy`

---

## Setup & Usage

### 1. Fingerprint Enrollment & Door Lock (Arduino UNO)

**Wiring:**
- Fingerprint Sensor TX/RX -> Arduino Digital Pins `2` and `3` (`SoftwareSerial mySerial(2, 3)`)
- Relay Module `IN` -> Arduino Digital Pin `4` (`RELAY_PIN`)
- Power -> `5V` and `GND`

**Steps:**
1. Install the **Adafruit Fingerprint Sensor Library** in Arduino IDE.
2. Upload [`arduino/fingerprint_enroll/fingerprint_enroll.ino`](arduino/fingerprint_enroll/fingerprint_enroll.ino).
3. Open Serial Monitor at `9600` baud, enter an ID (`1–127`), and scan the finger twice to store the template.
4. Upload [`arduino/fingerprint_lock/fingerprint_lock.ino`](arduino/fingerprint_lock/fingerprint_lock.ino) for normal door-unlock operation (`5000 ms` unlock pulse upon match).

### 2. Ignition Motor Controller (ESP32)

**Wiring:**
- L298N `IN1` -> ESP32 GPIO `14`
- L298N `IN2` -> ESP32 GPIO `12`

**Steps:**
1. Upload [`esp32/ignition_motor_control/ignition_motor_control.ino`](esp32/ignition_motor_control/ignition_motor_control.ino) to the ESP32.
2. Note the assigned COM port (e.g., `COM10` on Windows) for the Python host script.

### 3. Facial Recognition Host (Python)

1. Install dependencies:
   ```bash
   cd python
   pip install -r requirements.txt
   ```
2. Update `ser = serial.Serial('COM10', 115200, timeout=1)` and `droidcam_url` in [`python/face_recognition_ignition.py`](python/face_recognition_ignition.py) as needed for your setup (falls back to `cv2.VideoCapture(0)` if DroidCam is unavailable).
3. Run the script:
   ```bash
   python face_recognition_ignition.py
   ```
4. **Runtime Controls:**
   - First run captures and saves the authorized face to `authorized_faces/authorized_person.jpg`.
   - Enter the authorized user's name when prompted.
   - Press `r` to recapture the authorized face.
   - Press `n` to update the authorized person's name.
   - Press `q` to stop the motor and exit.

---

## Experimental Results

- **Fingerprint Authentication Time:** ~1.8 seconds average end-to-end (sensor matching time `< 0.5 s`, enrollment `< 1 s`).
- **Facial Recognition Accuracy:** > 90% under proper lighting conditions (`tolerance = 0.6`).
- **Hardware Coordination:** Reliable real-time serial communication between host, ESP32, and Arduino UNO lock/ignition actuators.

---

## Applications

- Personal vehicles (keyless biometric entry and ignition)
- Fleet management and corporate vehicles
- Car rental agencies
- Luxury and high-end vehicles
- Law enforcement and emergency vehicles
- Integration with smart vehicle systems (seat/mirror/climate personalization, ADAS)

---

## Limitations & Future Scope

| Current Limitation | Planned Enhancement |
|---|---|
| Sensitivity to low-light conditions in facial recognition | Infrared / low-light cameras and AI occlusion-robust models |
| Local-only biometric template storage | End-to-end encrypted cloud backup and remote access |
| No remote admin panel or mobile control | Android/iOS companion app for user management and logs |
| Single-source power dependency | Auxiliary battery / supercapacitor backup |
| No manual emergency override | Physical backup key or secure remote emergency unlock |
| Two biometric layers | Optional third biometric layer (voice recognition) + GPS/GSM theft alerts |

---

## Project Team & Mentors

- **Authors:**
  - **Shreya Magar** (Reg. No. `12300382`)
  - **Atharv Bhosale** (Reg. No. `12305493`)
  - **Muskan Mulani** (Reg. No. `12313574`)
- **Guidance:**
  - **Mrs. Reena Aggarwal** (Assistant Professor)
  - **Mr. Ashish Sharma** (Assistant Professor)
- **Institution:** School of Polytechnic, Lovely Professional University, Phagwara, Punjab, India (May 2025)

---

## References

1. Arwa M. Ali, Heisum M. Awad, Ibrahim K. Abdalgader, *"Authenticated Access Control for Vehicle Ignition System by Driver's License and Fingerprint Technology"*, IEEE ICCCEEE, 2020.
2. Arun Prakash Ragunathan, *"Vehicular security system with biometric authorization feature"*, US Patent `US20210309182A1`.
3. Raghu Nandan Avula, Cliff Zou, *"Improving Rider Safety Using QR Code & Fingerprint Biometrics"*, IEEE UEMCON, 2019.
4. Anthony Phipps, Karim Ouazzane, Vassil Vassilev, *"Enhancing Cyber Security Using Audio Techniques: A Public Key Infrastructure for Sound"*, IEEE TrustCom, 2020.
