"""Run YOLO26 models on sample clips and save annotated demo videos for the teaching kit."""
from pathlib import Path
import cv2
from ultralytics import YOLO

V = Path(r"D:/yolo26/teaching_kit/04_สื่อตัวอย่าง/คลิปวิดีโอ")
OUT = V / "ผลลัพธ์ตัวอย่าง"; OUT.mkdir(exist_ok=True)
M = Path(r"D:/yolo26/realtime_app/test_models")
jobs = [
    ("person-bicycle-car-detection.mp4", "yolo26n.pt", "detect_person-bicycle-car.mp4"),
    ("car-detection.mp4", "yolo26n.pt", "detect_car.mp4"),
    ("one-by-one-person-detection.mp4", "yolo26n-pose.pt", "pose_person.mp4"),
    ("people-detection.mp4", "yolo26n-seg.pt", "segment_people.mp4"),
    ("pedestrians_vtest.avi", "yolo26n.pt", "detect_pedestrians.mp4"),
]
MAX_FRAMES = 450
for src, model_name, out in jobs:
    cap = cv2.VideoCapture(str(V / src))
    if not cap.isOpened():
        print("cannot open", src); continue
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    model = YOLO(str(M / model_name))
    writer = None; n = 0
    while n < MAX_FRAMES:
        ok, frame = cap.read()
        if not ok:
            break
        im = model.predict(frame, verbose=False)[0].plot()
        if writer is None:
            h, w = im.shape[:2]
            writer = cv2.VideoWriter(str(OUT / out), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
        writer.write(im); n += 1
    cap.release(); writer and writer.release()
    print(out, n, "frames", f"{(OUT / out).stat().st_size / 1e6:.1f} MB")
