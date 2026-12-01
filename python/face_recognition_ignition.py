import cv2
import serial
import time
import face_recognition
import numpy as np
import os

# Configure serial connection to ESP32
ser = None
try:
    ser = serial.Serial('COM10', 115200, timeout=1) # Change port as needed
    print("Connected to ESP32")
    time.sleep(2) # Give time for connection to establish
except Exception as e:
    print(f"Failed to connect to ESP32: {e}")

# DroidCam URL - update with your phone's IP and port
droidcam_url = 'http://192.168.115.47:4747/' # Update this
cap = cv2.VideoCapture(droidcam_url)

# If DroidCam doesn't work, try webcam
if not cap.isOpened():
    print("Failed to connect to DroidCam, trying webcam...")
    cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Failed to open any camera")
    if ser:
        ser.close()
    exit()

# Create directory for storing the authorized face if it doesn't exist
if not os.path.exists('authorized_faces'):
    os.makedirs('authorized_faces')

# Path to store the authorized face
authorized_face_path = 'authorized_faces/authorized_person.jpg'
known_face_encoding = None
recognized_person_name = "Authorized Person" # Default name

# Function to capture and save a face as authorized
def capture_authorized_face():
    print("Capturing authorized face. Please position face in front of camera.")
    countdown = 5
    while countdown > 0:
        ret, frame = cap.read()
        if not ret:
            print("Failed to capture video")
            return False

        # Display countdown
        cv2.putText(frame, f"Capturing in: {countdown}", (10, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow('Capture Authorized Face', frame)
        cv2.waitKey(1000)
        countdown -= 1

    # Capture the frame
    ret, frame = cap.read()
    if not ret:
        print("Failed to capture video")
        return False

    # Detect faces in the frame
    face_locations = face_recognition.face_locations(frame)
    if len(face_locations) == 0:
        print("No face detected in the frame. Please try again.")
        return False

    # Save the first detected face
    top, right, bottom, left = face_locations[0]
    face_img = frame[top:bottom, left:right]
    cv2.imwrite(authorized_face_path, face_img)

    # Get the face encoding
    global known_face_encoding
    known_face_encoding = face_recognition.face_encodings(frame, [face_locations[0]])[0]

    print(f"Authorized face saved to {authorized_face_path}")
    return True

# Check if authorized face exists, if not, capture one
if not os.path.exists(authorized_face_path):
    if not capture_authorized_face():
        print("Failed to capture authorized face. Using first detected face as authorized.")
else:
    # Load previously saved authorized face
    authorized_img = face_recognition.load_image_file(authorized_face_path)
    face_locations = face_recognition.face_locations(authorized_img)
    if len(face_locations) > 0:
        known_face_encoding = face_recognition.face_encodings(authorized_img, face_locations)[0]
        print("Loaded authorized face from file.")
    else:
        print("No face found in the stored image. Please delete the file and run again.")
        if not capture_authorized_face():
            print("Failed to capture authorized face. Using first detected face as authorized.")

# Name input
user_input = input("Enter name for the authorized person (or press Enter for default): ")
if user_input.strip():
    recognized_person_name = user_input

authorized_person_detected_prev = False
motor_state = "S" # Start with motor stopped

# Process frames from the camera
while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to capture video")
        break

    # Find all faces in the current frame
    face_locations = face_recognition.face_locations(frame)
    face_encodings = face_recognition.face_encodings(frame, face_locations)

    authorized_person_detected = False
    face_names = []

    # Check each detected face
    for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
        # If we have no authorized face yet, use the first one we see
        if known_face_encoding is None and len(face_locations) > 0:
            known_face_encoding = face_encoding
            cv2.imwrite(authorized_face_path, frame[top:bottom, left:right])
            print(f"First detected face saved as authorized face to {authorized_face_path}")

        # Compare with known face(s)
        if known_face_encoding is not None:
            # Compare faces with a tolerance (lower = more strict)
            matches = face_recognition.compare_faces([known_face_encoding], face_encoding, tolerance=0.6)
            name = "Unknown"

            # If a match is found
            if matches[0]:
                name = recognized_person_name
                authorized_person_detected = True

            face_names.append(name)

            # Draw a rectangle around the face
            color = (0, 255, 0) if name == recognized_person_name else (0, 0, 255)
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

            # Draw a label with the name below the face
            cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
            cv2.putText(frame, name, (left + 6, bottom - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 1)

    # Control the motor based on authorized face detection
    if authorized_person_detected and not authorized_person_detected_prev:
        if ser:
            ser.write(b'F') # Forward
            motor_state = "F"
            print(f"{recognized_person_name} detected - Motor ON")
    elif not authorized_person_detected and authorized_person_detected_prev:
        if ser:
            ser.write(b'S') # Stop
            motor_state = "S"
            print("Authorized person not detected - Motor OFF")

    # Update previous state
    authorized_person_detected_prev = authorized_person_detected

    # Display status on frame
    status = f"{recognized_person_name} Detected: Motor ON" if authorized_person_detected else "Unauthorized/No Face: Motor OFF"
    cv2.putText(frame, status, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    cv2.putText(frame, f"Motor: {motor_state}", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

    # Display the resulting image
    cv2.imshow('Specific Face Recognition', frame)

    # Add a 'r' key to recapture the authorized face
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('r'):
        print("Recapturing authorized face...")
        if capture_authorized_face():
            print("Authorized face updated!")
    elif key == ord('n'):
        user_input = input("Enter new name for the authorized person: ")
        if user_input.strip():
            recognized_person_name = user_input
            print(f"Name updated to: {recognized_person_name}")

# Clean up
cap.release()
cv2.destroyAllWindows()
if ser:
    ser.write(b'S') # Stop motor before closing
    ser.close()
