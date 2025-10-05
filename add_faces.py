import cv2
import pickle
import numpy as np
import os

# --- Initialize ---
video = cv2.VideoCapture(0)
facedetect = cv2.CascadeClassifier('data/haarcascade_frontalface_default.xml')

faces_data = []
i = 0

name = input("Enter Your Name: ").strip()

# --- Create data folder if it doesn't exist ---
if not os.path.exists('data'):
    os.makedirs('data')

# --- Start capturing face data ---
while True:
    ret, frame = video.read()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = facedetect.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        crop_img = frame[y:y+h, x:x+w]
        resized_img = cv2.resize(crop_img, (50, 50))

        if len(faces_data) < 100 and i % 10 == 0:
            faces_data.append(resized_img)

        i += 1
        cv2.putText(frame, f"Images: {len(faces_data)}", (20, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

    cv2.imshow("Capturing Faces", frame)

    # Break on 'q' or when 100 images are captured
    if cv2.waitKey(1) == ord('q') or len(faces_data) == 100:
        break

video.release()
cv2.destroyAllWindows()

# --- Save face data if exactly 100 faces were captured ---
if len(faces_data) != 100:
    print(f"❌ Only {len(faces_data)} images captured. Please try again.")
    exit()

# --- Prepare face data ---
faces_data = np.asarray(faces_data)
faces_data = faces_data.reshape(100, -1)

# --- Load existing names or create new ---
if 'names.pkl' in os.listdir('data/'):
    with open('data/names.pkl', 'rb') as f:
        names = pickle.load(f)
    names.extend([name] * 100)
else:
    names = [name] * 100

with open('data/names.pkl', 'wb') as f:
    pickle.dump(names, f)

# --- Load existing faces or create new ---
if 'faces_data.pkl' in os.listdir('data/'):
    with open('data/faces_data.pkl', 'rb') as f:
        faces = pickle.load(f)
    faces = np.append(faces, faces_data, axis=0)
else:
    faces = faces_data

with open('data/faces_data.pkl', 'wb') as f:
    pickle.dump(faces, f)

# --- Final status ---
print(f"✅ Saved 100 faces for '{name}' successfully.")
print(f"📁 Total faces saved in dataset: {faces.shape[0]}")
