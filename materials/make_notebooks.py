"""Generate the Colab notebooks for the teaching kit (same code as in the handout)."""
import json
import sys
from pathlib import Path

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else r"D:/yolo26/teaching_kit/03_โค้ด_Colab")
OUT.mkdir(parents=True, exist_ok=True)


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(keepends=True)}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.strip("\n").splitlines(keepends=True)}


def save(name, cells, gpu=False):
    nb = {"nbformat": 4, "nbformat_minor": 0,
          "metadata": {"colab": {"provenance": []}, "kernelspec": {"name": "python3", "display_name": "Python 3"},
                       "language_info": {"name": "python"}},
          "cells": cells}
    if gpu:
        nb["metadata"]["accelerator"] = "GPU"
        nb["metadata"]["colab"]["gpuType"] = "T4"
    (OUT / name).write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    print("saved", name)


def lab(n, title, prompt, src, note=""):
    return [md(f"## Lab {n} : {title}\n\n**Prompt สำหรับ Gemini**\n\n> {prompt}\n\n{note}"), code(src)]


cells = [md("""# YOLO26 Vibe Coding : Lab 1–10
ใช้คู่กับเอกสาร *การใช้ YOLO สำหรับการตรวจจับวัตถุในรูปภาพ (ฉบับปรับปรุงครั้งที่ 6)*

**วิธีใช้:** ลองพิมพ์ Prompt ให้ Gemini เขียนโค้ดเองก่อน ถ้ารันไม่ผ่านค่อยรันเซลล์โค้ดตัวอย่างในไฟล์นี้
(Lab 1–10 ใช้ CPU ได้ ไม่ต้องเปิด GPU)""")]
cells += lab(1, "ติดตั้งไลบรารี Ultralytics",
             "ติดตั้งไลบรารี ultralytics เวอร์ชันล่าสุด แล้วตรวจสอบว่าติดตั้งสำเร็จ แสดงเวอร์ชันและบอกว่าใช้ GPU ได้ไหม",
             """!pip install -U ultralytics

import ultralytics
ultralytics.checks()   # ต้องได้ ultralytics 8.4 ขึ้นไป""")
cells += lab(2, "ตรวจจับวัตถุในภาพตัวอย่าง",
             "ใช้ ultralytics โหลดโมเดล yolo26n.pt แล้วตรวจจับวัตถุในภาพ https://ultralytics.com/images/bus.jpg จากนั้นแสดงภาพผลลัพธ์ที่มีกรอบ",
             """from ultralytics import YOLO

# โหลดโมเดล (ครั้งแรกจะดาวน์โหลดอัตโนมัติ)
model = YOLO("yolo26n.pt")
url = "https://ultralytics.com/images/bus.jpg"
results = model(url)
results[0].show()   # แสดงภาพพร้อมกรอบ""",
             "⚠️ Gemini อาจเขียน `yolov8n.pt` แทน ให้ตรวจและสั่งแก้เป็น `yolo26n.pt`")
cells += lab(3, "อัปโหลดภาพของตัวเอง",
             "เขียนโค้ดให้ฉันอัปโหลดรูปจากเครื่องคอมพิวเตอร์ แล้วใช้โมเดล yolo26n.pt ของ ultralytics ตรวจจับวัตถุในทุกรูปที่อัปโหลด และแสดงผล",
             """from google.colab import files
from ultralytics import YOLO

uploaded = files.upload()   # กด Choose Files
model = YOLO("yolo26n.pt")
for name in uploaded:
    results = model(name)
    results[0].show()""")
cells += lab(4, "นับจำนวนวัตถุแต่ละชนิด",
             "ต่อจากโค้ดก่อนหน้า ให้นับว่าในภาพเจอวัตถุแต่ละชนิดกี่ชิ้น แล้วพิมพ์ออกมาเป็นภาษาไทย เช่น 'เจอ person 4 ชิ้น'",
             """from collections import Counter

r = results[0]
counts = Counter(
    r.names[int(c)] for c in r.boxes.cls)
for name, n in counts.items():
    print(f"เจอ {name} {n} ชิ้น")
print("รวมทั้งหมด", len(r.boxes), "ชิ้น")""")
cells += lab(5, "เลือกเฉพาะวัตถุที่สนใจ + ปรับ confidence",
             "ตรวจจับเฉพาะคน (class 0) ในภาพ bus.jpg โดยแสดงเฉพาะกรอบที่ความมั่นใจมากกว่า 0.5 แล้วแสดงภาพผลลัพธ์",
             """url = "https://ultralytics.com/images/bus.jpg"
# classes=[0] คือคน (ใส่หลายค่าได้ เช่น [0, 5])
results = model.predict(url, classes=[0],
                        conf=0.5)
results[0].show()""")
cells += lab(6, "ดูพิกัดของกรอบ",
             "พิมพ์ข้อมูลของทุกกรอบที่เจอ ได้แก่ ชื่อวัตถุ ความมั่นใจ (เป็น %) และพิกัด x1 y1 x2 y2 รวมถึงความกว้างและความสูงของกรอบ",
             """r = results[0]
for box in r.boxes:
    x1, y1, x2, y2 = box.xyxy[0].int().tolist()
    name = r.names[int(box.cls)]
    conf = float(box.conf) * 100
    print(name, f"{conf:.0f}%", (x1, y1), (x2, y2))
    print("   กว้าง", x2 - x1, "สูง", y2 - y1)""")
cells += lab(7, "Segmentation : ระบายพื้นที่วัตถุ",
             "ใช้โมเดล yolo26n-seg.pt ของ ultralytics แบ่งส่วนวัตถุ (segmentation) ในภาพ bus.jpg แสดงผลลัพธ์ และบอกพื้นที่ของแต่ละวัตถุเป็นจำนวนพิกเซล",
             """model = YOLO("yolo26n-seg.pt")
url = "https://ultralytics.com/images/bus.jpg"
r = model(url)[0]
r.show()
for mask, c in zip(r.masks.data, r.boxes.cls):
    area = int(mask.sum())   # นับพิกเซลของวัตถุ
    print(r.names[int(c)], area, "พิกเซล")""")
cells += lab(8, "Pose : ตรวจท่าทาง",
             "ใช้โมเดล yolo26n-pose.pt ตรวจท่าทางคนในภาพ https://ultralytics.com/images/zidane.jpg แสดงผล และบอกว่าแต่ละคนยกมือขวาสูงกว่าไหล่หรือไม่",
             """model = YOLO("yolo26n-pose.pt")
url = "https://ultralytics.com/images/zidane.jpg"
r = model(url)[0]
r.show()
for i, kp in enumerate(r.keypoints.xy):
    shoulder_y = kp[6][1]   # 6 = ไหล่ขวา
    wrist_y = kp[10][1]     # 10 = ข้อมือขวา
    # y น้อยกว่า = สูงกว่า, 0 = มองไม่เห็นจุดนั้น
    if 0 < wrist_y < shoulder_y:
        print(f"คนที่ {i+1}: ยกมือขวา")
    else:
        print(f"คนที่ {i+1}: ไม่ได้ยกมือขวา")""")
cells += lab(9, "Classification : ภาพนี้คืออะไร",
             "ใช้โมเดล yolo26n-cls.pt จำแนกภาพ bus.jpg แล้วพิมพ์ 5 อันดับแรกที่โมเดลคิดว่าเป็น พร้อมความมั่นใจเป็นเปอร์เซ็นต์",
             """model = YOLO("yolo26n-cls.pt")
url = "https://ultralytics.com/images/bus.jpg"
r = model(url)[0]
for i in r.probs.top5:
    p = float(r.probs.data[i]) * 100
    print(r.names[i], f"{p:.1f}%")""")
cells += lab(10, "ตรวจจับในวิดีโอ",
             "อัปโหลดไฟล์วิดีโอจากเครื่อง ใช้ yolo26n.pt ตรวจจับวัตถุทุกเฟรม บันทึกเป็นวิดีโอผลลัพธ์ แล้วดาวน์โหลดกลับมาที่เครื่อง",
             """from google.colab import files
import glob

name = list(files.upload())[0]
model = YOLO("yolo26n.pt")
results = model.predict(name, stream=True,
                        save=True,
                        project="/content/out",
                        name="video", exist_ok=True)
for r in results:
    pass   # ประมวลผลทีละเฟรม
out = glob.glob("/content/out/video/*")[0]
files.download(out)   # ได้ไฟล์ .avi""",
             "ใช้คลิปในโฟลเดอร์ `04_สื่อตัวอย่าง/คลิปวิดีโอ` ได้ (เลือกคลิปสั้น ๆ)")
save("Lab_01-10_YOLO26.ipynb", cells)

D = "/content/drive/MyDrive/yolo_runs/ws_detect"
cells = [md("""# Workshop : ฝึกโมเดลตรวจจับวัตถุ (Object Detection) ด้วย YOLO26
**ก่อนเริ่ม**
1. Export ชุดข้อมูลจาก Roboflow เป็น format **YOLO26** → Download zip → เปลี่ยนชื่อเป็น `dataset.zip`
2. อัปโหลด `dataset.zip` ไว้ที่ **My Drive** ชั้นนอกสุด
3. Runtime → Change runtime type → **T4 GPU** → Save"""),
         md("## 1. ติดตั้ง ultralytics"), code("!pip install -U ultralytics"),
         md("## 2. เชื่อม Google Drive และแตกไฟล์\n> เชื่อมต่อ Google Drive แล้วแตกไฟล์ /content/drive/MyDrive/dataset.zip ไปไว้ที่ /content/dataset จากนั้นแสดงเนื้อหาไฟล์ data.yaml และนับจำนวนภาพในโฟลเดอร์ train valid test"),
         code("""from google.colab import drive
drive.mount("/content/drive")

%cd /content/drive/MyDrive
!unzip -q -o dataset.zip -d /content/dataset
!cat /content/dataset/data.yaml

import glob
for s in ["train", "valid", "test"]:
    p = f"/content/dataset/{s}/images/*"
    print(s, len(glob.glob(p)), "ภาพ")"""),
         md("## 3. ฝึกโมเดล (ประมาณ 10–20 นาทีบน T4)\n⚠️ ต้องมีภาพใน **valid** อย่างน้อย 1 ภาพ ถ้าเป็น 0 ให้กลับไปแบ่ง Train/Valid ใน Roboflow"),
         code("""from ultralytics import YOLO

model = YOLO("yolo26n.pt")   # pretrained
model.train(
    data="/content/dataset/data.yaml",
    epochs=100,
    imgsz=640,
    batch=16,
    project="/content/drive/MyDrive/yolo_runs",
    name="ws_detect",
    exist_ok=True,   # ใช้โฟลเดอร์เดิม
)"""),
         md("## 4. ดูกราฟผลการฝึก"),
         code(f"""from IPython.display import Image, display
d = "{D}"
display(Image(f"{{d}}/results.png"))
display(Image(f"{{d}}/confusion_matrix.png"))"""),
         md("## 5. ทดสอบกับภาพใหม่ที่ไม่เคยใช้ฝึก"),
         code(f"""from google.colab import files
from ultralytics import YOLO

d = "{D}"
model = YOLO(f"{{d}}/weights/best.pt")
print(model.names)   # รายชื่อ class ของเรา
for name in files.upload():
    model(name, conf=0.5)[0].show()"""),
         md("## 6. ดาวน์โหลด best.pt ไปใช้กับโปรแกรม YOLO-Detector\nเสร็จแล้ว Runtime → **Disconnect and delete runtime**"),
         code(f"""from google.colab import files
d = "{D}"
files.download(f"{{d}}/weights/best.pt")"""),
         md("## (ถ้าฝึกค้างกลางทาง) ฝึกต่อจาก last.pt"),
         code(f"""from ultralytics import YOLO
model = YOLO("{D}/weights/last.pt")
model.train(resume=True)""")]
save("Workshop_Detection_Train.ipynb", cells, gpu=True)

cells = [md("# ภาคผนวก : Workshop Classification / Segmentation / OBB\nเปิด **T4 GPU** ก่อน แล้วรันเฉพาะส่วนที่ต้องการ"),
         code("!pip install -U ultralytics\nfrom google.colab import drive\ndrive.mount('/content/drive')"),
         md("## ก. Classification\nRoboflow: Project Type **Classification** → Export format **Folder Structure** → ตั้งชื่อ `dataset_cls.zip`"),
         code("""%cd /content/drive/MyDrive
!unzip -q -o dataset_cls.zip -d /content/dataset_cls
from ultralytics import YOLO
model = YOLO("yolo26n-cls.pt")
model.train(
    data="/content/dataset_cls",
    epochs=50, imgsz=224,
    project="/content/drive/MyDrive/yolo_runs",
    name="ws_cls", exist_ok=True)"""),
         md("## ข. Segmentation\nRoboflow: Project Type **Instance Segmentation** (Polygon / Smart Polygon) → Export format **YOLO26** → ตั้งชื่อ `dataset_seg.zip`"),
         code("""%cd /content/drive/MyDrive
!unzip -q -o dataset_seg.zip -d /content/dataset_seg
from ultralytics import YOLO
model = YOLO("yolo26n-seg.pt")
model.train(
    data="/content/dataset_seg/data.yaml",
    epochs=100, imgsz=640,
    project="/content/drive/MyDrive/yolo_runs",
    name="ws_seg", exist_ok=True)"""),
         md("## ค. Oriented Bounding Box (OBB)\nRoboflow: Polygon 4 จุด → Export format **YOLOv8 Oriented Bounding Boxes** → ตั้งชื่อ `dataset_obb.zip`"),
         code("""%cd /content/drive/MyDrive
!unzip -q -o dataset_obb.zip -d /content/dataset_obb
from ultralytics import YOLO
model = YOLO("yolo26n-obb.pt")
model.train(
    data="/content/dataset_obb/data.yaml",
    epochs=100, imgsz=640,
    project="/content/drive/MyDrive/yolo_runs",
    name="ws_obb", exist_ok=True)""")]
save("Appendix_Cls_Seg_OBB.ipynb", cells, gpu=True)
