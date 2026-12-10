import cv2
import face_recognition
import numpy as np
import pickle
import os
import tkinter as tk
from tkinter import messagebox, simpledialog
import datetime
import logging
import time
import pygame  # For playing custom alarm sound

class FaceRecognitionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Face Recognition App")
        self.root.geometry("300x350")

        # Initialize camera
        self.cap = None

        # Directory for saving images and encodings
        self.save_dir = "face_images"
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)

        # Setup logging for attendance
        logging.basicConfig(filename="attendance_log.txt", level=logging.INFO,
                           format="%(asctime)s - %(message)s")

        # Load Haar Cascade for face detection
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        if self.face_cascade.empty():
            messagebox.showerror("Error", "Could not load Haar Cascade classifier.")

        # Initialize pygame for sound
        pygame.mixer.init()
        try:
            self.alarm_sound = pygame.mixer.Sound("alarm.wav")
        except Exception as e:
            messagebox.showerror("Error", f"Could not load alarm sound: {e}")
            self.alarm_sound = None

        # Create GUI elements
        self.train_button = tk.Button(root, text="Train (Register Face)", command=self.train_face, font=("Arial", 14))
        self.train_button.pack(pady=10)

        self.detect_button = tk.Button(root, text="Detect (Recognize Face)", command=self.detect_face, font=("Arial", 14))
        self.detect_button.pack(pady=10)

        self.list_button = tk.Button(root, text="List Faces", command=self.list_faces, font=("Arial", 14))
        self.list_button.pack(pady=10)

        self.delete_button = tk.Button(root, text="Delete Face", command=self.delete_face, font=("Arial", 14))
        self.delete_button.pack(pady=10)

        self.drive_button = tk.Button(root, text="Drive Mode", command=self.drive_mode, font=("Arial", 14))
        self.drive_button.pack(pady=10)

        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = tk.Label(root, textvariable=self.status_var, font=("Arial", 10), anchor="w")
        status_bar.pack(fill="x", padx=10, pady=5)

    def open_camera(self, index=0):
        if self.cap is None or not self.cap.isOpened():
            self.cap = cv2.VideoCapture(index)
            if not self.cap.isOpened():
                self.cap = cv2.VideoCapture(index + 1)
                if not self.cap.isOpened():
                    self.status_var.set("Error: Could not open camera.")
                    messagebox.showerror("Error", "Could not open camera. Try changing the camera index.")
                    return False
        return True

    def close_camera(self):
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        cv2.destroyAllWindows()

    def train_face(self):
        name = simpledialog.askstring("Input", "Enter your name:", parent=self.root)
        if not name:
            messagebox.showwarning("Warning", "Name cannot be empty.")
            return

        if not self.open_camera():
            return

        face_encodings = []
        image_count = 0
        max_images = 10
        self.status_var.set("Press 'c' to capture, 'q' to finish (min 1 image).")

        while image_count < max_images:
            ret, frame = self.cap.read()
            if not ret:
                self.status_var.set("Error: Could not read frame.")
                messagebox.showerror("Error", "Could not read frame.")
                break

            cv2.imshow('Register Face', frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('c'):
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                encodings = face_recognition.face_encodings(rgb_frame)
                if len(encodings) > 0:
                    face_encodings.append(encodings[0])
                    image_path = os.path.join(self.save_dir, f"{name}_{image_count}.jpg")
                    cv2.imwrite(image_path, frame)
                    image_count += 1
                    self.status_var.set(f"Captured image {image_count}/{max_images}")
                else:
                    self.status_var.set("No face detected. Try again.")

            elif key == ord('q') and image_count > 0:
                break

        self.close_camera()

        if face_encodings:
            data = {"name": name, "encodings": face_encodings}
            with open(f"{self.save_dir}/{name}_encodings.pkl", "wb") as f:
                pickle.dump(data, f)
            self.status_var.set(f"Registered {name} with {image_count} images.")
            messagebox.showinfo("Success", f"Registered {name} with {image_count} images.")
        else:
            self.status_var.set("No faces captured. Registration failed.")
            messagebox.showerror("Error", "No faces captured. Registration failed.")

    def detect_face(self):
        known_encodings = []
        known_names = []

        for file_name in os.listdir(self.save_dir):
            if file_name.endswith("_encodings.pkl"):
                with open(os.path.join(self.save_dir, file_name), "rb") as f:
                    data = pickle.load(f)
                    known_encodings.extend(data["encodings"])
                    known_names.extend([data["name"]] * len(data["encodings"]))

        if not known_encodings:
            self.status_var.set("Error: No registered faces found.")
            messagebox.showerror("Error", "No registered faces found.")
            return

        if not self.open_camera():
            return

        self.status_var.set("Detecting faces... Press 'q' to stop.")

        while True:
            ret, frame = self.cap.read()
            if not ret:
                self.status_var.set("Error: Could not read frame.")
                messagebox.showerror("Error", "Could not read frame.")
                break

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.6)
                name = "Unknown"
                confidence = 0

                if True in matches:
                    face_distances = face_recognition.face_distance(known_encodings, face_encoding)
                    best_match_index = np.argmin(face_distances)
                    if matches[best_match_index]:
                        name = known_names[best_match_index]
                        confidence = (1 - face_distances[best_match_index]) * 100
                        logging.info(f"Recognized {name} with {confidence:.2f}% confidence")
                        self.status_var.set(f"Recognized: {name} ({confidence:.2f}%)")

                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                cv2.putText(frame, f"{name} ({confidence:.2f}%)", (left, top-10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

            cv2.imshow('Face Recognition', frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        self.close_camera()
        self.status_var.set("Ready")

    def drive_mode(self):
        if not self.open_camera():
            return

        self.status_var.set("Drive Mode: Monitoring movement... Press 'q' to stop.")

        last_position = None
        no_movement_start = None
        movement_threshold = 10  # Pixels
        no_movement_duration = 5  # Seconds
        show_warning = False
        warning_start_time = None
        warning_display_duration = 3  # Seconds to display the warning message on the frame

        while True:
            ret, frame = self.cap.read()
            if not ret:
                self.status_var.set("Error: Could not read frame.")
                messagebox.showerror("Error", "Could not read frame.")
                break

            # Convert to grayscale for Haar Cascade
            gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray_frame, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

            if len(faces) > 0:
                # Get the position of the first face (x, y, w, h)
                x, y, w, h = faces[0]
                current_position = (x, y)

                if last_position is not None:
                    # Calculate movement
                    movement = np.sqrt((current_position[0] - last_position[0])**2 +
                                      (current_position[1] - last_position[1])**2)

                    if movement < movement_threshold:
                        if no_movement_start is None:
                            no_movement_start = time.time()
                        else:
                            elapsed_time = time.time() - no_movement_start
                            if elapsed_time >= no_movement_duration:
                                # Play alarm sound
                                if self.alarm_sound:
                                    self.alarm_sound.play()
                                self.status_var.set("Warning: No movement detected!")
                                show_warning = True
                                warning_start_time = time.time()
                                no_movement_start = time.time()  # Reset timer after alarm
                    else:
                        no_movement_start = None
                        self.status_var.set("Drive Mode: Monitoring movement...")

                last_position = current_position

                # Draw rectangle around face
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

                # Show warning message on the frame
                if show_warning:
                    cv2.putText(frame, "Warning: No Movement!", (50, 50),
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                    if time.time() - warning_start_time >= warning_display_duration:
                        show_warning = False
            else:
                last_position = None
                no_movement_start = None
                self.status_var.set("Drive Mode: No face detected.")

            cv2.imshow('Drive Mode', frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        self.close_camera()
        self.status_var.set("Ready")

    def load_encodings(self):
        known_encodings = []
        known_names = []
        for file_name in os.listdir(self.save_dir):
            if file_name.endswith("_encodings.pkl"):
                with open(os.path.join(self.save_dir, file_name), "rb") as f:
                    data = pickle.load(f)
                    known_encodings.extend(data["encodings"])
                    known_names.extend([data["name"]] * len(data["encodings"]))
        return known_encodings, known_names

    def list_faces(self):
        known_encodings, known_names = self.load_encodings()
        if not known_names:
            self.status_var.set("No faces registered.")
            messagebox.showinfo("Faces", "No faces registered.")
            return

        unique_names = sorted(set(known_names))
        face_counts = {name: known_names.count(name) for name in unique_names}
        message = "\n".join([f"{name}: {count} images" for name, count in face_counts.items()])
        messagebox.showinfo("Registered Faces", message)
        self.status_var.set("Listed registered faces.")

    def delete_face(self):
        known_encodings, known_names = self.load_encodings()
        if not known_names:
            self.status_var.set("No faces registered.")
            messagebox.showinfo("Delete Face", "No faces registered.")
            return

        unique_names = sorted(set(known_names))
        name = simpledialog.askstring("Delete Face", "Enter name to delete:", parent=self.root)
        if not name or name not in unique_names:
            self.status_var.set("Name not found.")
            messagebox.showwarning("Warning", "Name not found.")
            return

        for file_name in os.listdir(self.save_dir):
            if file_name.startswith(f"{name}_"):
                os.remove(os.path.join(self.save_dir, file_name))
        self.status_var.set(f"Deleted {name}'s data.")
        messagebox.showinfo("Success", f"Deleted {name}'s data.")

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    root = tk.Tk()
    app = FaceRecognitionApp(root)
    app.run()