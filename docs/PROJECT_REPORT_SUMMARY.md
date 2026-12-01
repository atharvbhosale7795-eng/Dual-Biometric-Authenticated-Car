# Project Report Summary — Dual Biometric Authenticated Car

- **Program:** Diploma in Electronics and Communication Engineering
- **Institution:** School of Polytechnic, Lovely Professional University (LPU), Phagwara, Punjab
- **Submission Date:** May 2025 (Work carried out January–May 2025)
- **Team Members:** Shreya Magar (`12300382`), Atharv Bhosale (`12305493`), Muskan Mulani (`12313574`)
- **Project Guides:** Mrs. Reena Aggarwal (Assistant Professor), Mr. Ashish Sharma (Assistant Professor)

---

## 1. Motivation & Problem Statement

Conventional car security systems relying on physical keys, RFID tags, or single-factor mobile apps are susceptible to theft, duplication, or hacking. Single-factor authentication does not provide sufficient protection against unauthorized access. Combining two independent biometric traits—something the user *has* (fingerprint) and something the user *is* (facial identity)—substantially minimizes false acceptances and makes the system resilient against spoofing.

## 2. Objectives

1. Design and implement a dual biometric authentication system combining fingerprint and facial recognition for secure vehicle access.
2. Integrate hardware components including a fingerprint sensor, camera, microcontrollers (Arduino UNO & ESP32), and relay/driver-based door and ignition controls.
3. Develop software modules for biometric enrollment, storage, real-time capture, and verification.
4. Achieve real-time performance with acceptable accuracy and response speed.
5. Evaluate reliability across varying operating conditions and create a scalable framework for future smart-car features.

## 3. Methodology & Working Sequence

1. **Stage 1 — Door Unlocking (Fingerprint Authentication):**
   - The user scans their finger on the R307/GT-521F52 optical sensor.
   - The Arduino UNO compares the scan against stored templates.
   - On a valid match, the relay module activates the door unlocking mechanism for 5 seconds; on failure, access is denied.
2. **Stage 2 — Ignition Control (Facial Recognition):**
   - After entering the vehicle, the camera (DroidCam / USB webcam) captures live video frames.
   - Python (`OpenCV` + `face_recognition`) detects faces and compares embeddings against the authorized face image (`authorized_faces/authorized_person.jpg`, `tolerance=0.6`).
   - When an authorized face is detected, Python sends `'F'` over Serial (`115200` baud) to the ESP32, which drives the L298N (`IN1 = HIGH`, `IN2 = LOW`) to power the ignition motor.
   - When no authorized face is present, `'S'` is sent to keep the ignition motor off.

## 4. Key Results

- **Average Fingerprint Authentication Time:** ~1.8 seconds
- **Facial Recognition Accuracy:** > 90% under proper lighting conditions
- **Fail-Safe Behavior:** Denial at either stage blocks vehicle entry or ignition activation.

## 5. References

1. Arwa M. Ali, Heisum M. Awad, Ibrahim K. Abdalgader, *"Authenticated Access Control for Vehicle Ignition System by Driver's License and Fingerprint Technology"*, 2020 International Conference on Computer, Control, Electrical, and Electronics Engineering (ICCCEEE), IEEE Xplore.
2. Arun Prakash Ragunathan, *"Vehicular security system with biometric authorization feature"*, US20210309182A1, Google Patents.
3. Raghu Nandan Avula, Cliff Zou, *"Improving Rider Safety Using QR Code & Fingerprint Biometrics"*, 2019 IEEE 10th Annual Ubiquitous Computing, Electronics & Mobile Communication Conference (UEMCON), IEEE Xplore.
4. Anthony Phipps, Karim Ouazzane, Vassil Vassilev, *"Enhancing Cyber Security Using Audio Techniques: A Public Key Infrastructure for Sound"*, 2020 IEEE 19th International Conference on Trust, Security and Privacy in Computing and Communications (TrustCom), IEEE Xplore.
