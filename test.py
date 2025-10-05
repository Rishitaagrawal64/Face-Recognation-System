from sklearn.neighbors import KNeighborsClassifier
import cv2
import pickle
import numpy as np
import os
import csv
import time
from datetime import datetime
from win32com.client import Dispatch

# --------------------------
# 🔊 Text-to-speech
# --------------------------
def speak(str1):
    speaker = Dispatch("SAPI.SpVoice")
    speaker.Speak(str1)

# --------------------------
# 🎥 Open webcam
# --------------------------
video = cv2.VideoCapture(0)

# --------------------------
# 👁️ Load Haar Cascade
# --------------------------
facedetect = cv2.CascadeClassifier('data/haarcascade_frontalface_default.xml')

# --------------------------
# 📦 Load training data
# --------------------------
with open('data/names.pkl', 'rb') as w:
    LABELS = pickle.load(w)

with open('data/faces_data.pkl', 'rb') as f:
    FACES = pickle.load(f)

# 🔧 Ensure FACES and LABELS match
if FACES.shape[0] != len(LABELS):
    print(f"⚠️ Mismatch: FACES = {FACES.shape[0]}, LABELS = {len(LABELS)}")
    min_len = min(FACES.shape[0], len(LABELS))
    FACES = FACES[:min_len]
    LABELS = LABELS[:min_len]
    print("✅ Trimmed to match.")

print('✅ Faces matrix shape:', FACES.shape)
print('✅ Number of labels:', len(LABELS))

# --------------------------
# 🧠 Train KNN
# --------------------------
knn = KNeighborsClassifier(n_neighbors=5)
knn.fit(FACES, LABELS)

# 🗂️ Column names
COL_NAMES = ['NAME', 'TIME']

# 🎯 Attendance taken names
taken_names = set()

while True:
    ret, frame = video.read()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = facedetect.detectMultiScale(gray, 1.3, 5)

    ts = time.time()
    date = datetime.fromtimestamp(ts).strftime("%d-%m-%Y")
    timestamp = datetime.fromtimestamp(ts).strftime("%H:%M:%S")
    attendance_file = f"Attendance/Attendance_{date}.csv"
    os.makedirs("Attendance", exist_ok=True)  # Ensure folder exists

    frame_attendance = []  # temporary list for this frame

    for (x, y, w, h) in faces:
        crop_img = frame[y:y + h, x:x + w]
        gray_crop = cv2.cvtColor(crop_img, cv2.COLOR_BGR2GRAY)
        resized_img = cv2.resize(gray_crop, (75, 100)).flatten().reshape(1, -1)

        output = knn.predict(resized_img)
        name = output[0]

        # Annotate frame
        cv2.rectangle(frame, (x, y), (x + w, y + h), (50, 50, 255), 2)
        cv2.rectangle(frame, (x, y - 40), (x + w, y), (50, 50, 255), -1)
        cv2.putText(frame, name, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)

        # Save attendance only if not already taken
        if name not in taken_names:
            frame_attendance.append([name, timestamp])

    # 👀 Show live camera
    cv2.imshow("Face Attendance", frame)

    key = cv2.waitKey(1)

    if key == ord('o'):  # Press 'o' to take attendance
        if frame_attendance:
            speak("Attendance Taken.")
            # Write header if new file
            file_exists = os.path.isfile(attendance_file)
            with open(attendance_file, 'a', newline='') as f:
                writer = csv.writer(f)
                if not file_exists:
                    writer.writerow(COL_NAMES)
                for entry in frame_attendance:
                    writer.writerow(entry)
                    taken_names.add(entry[0])  # mark name as taken
        else:
            speak("No new faces to mark attendance.")

    if key == ord('q'):  # Press 'q' to quit
        break

video.release()
cv2.destroyAllWindows()
