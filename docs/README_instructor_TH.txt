ชุดสื่อการสอน : การใช้ YOLO สำหรับการตรวจจับวัตถุในรูปภาพ (ฉบับปรับปรุงครั้งที่ 6)
==========================================================================

โครงสร้างโฟลเดอร์
-----------------
01_เอกสาร/
    yoloee_v6.pdf ............ เอกสารประกอบการสอน 101 หน้า (Part 1 ทฤษฎี, Part 2 Vibe Coding, Workshop, ภาคผนวก)

02_โปรแกรม_YOLO-Detector/
    YOLO-Detector-v1.0-win64.zip ... โปรแกรมตรวจจับ realtime สำหรับ Windows (แตกไฟล์แล้วเปิด YOLO-Detector.exe)
    README_TH.txt .................. วิธีใช้สำหรับผู้เรียน

03_โค้ด_Colab/   (อัปโหลดเข้า Google Colab: File > Upload notebook)
    Lab_01-10_YOLO26.ipynb ......... Prompt + โค้ดสำรองของ Lab 1-10 (ใช้ CPU ได้)
    Workshop_Detection_Train.ipynb . ขั้นตอนฝึกโมเดล Object Detection จาก dataset.zip ของ Roboflow (ต้องเปิด T4 GPU)
    Appendix_Cls_Seg_OBB.ipynb ..... ภาคผนวก: ฝึก Classification / Segmentation / OBB

04_สื่อตัวอย่าง/
    รูปภาพ/ทดสอบ_detect_pose/ ...... ภาพสำหรับ Lab 3 (อัปโหลดภาพของตัวเอง) และทดสอบ detect / segment / pose / classify
    รูปภาพ/ทดสอบ_obb_มุมสูง/ ........ ภาพมุมสูง (ท่าเรือ) สำหรับทดสอบ yolo26n-obb.pt
    รูปภาพ/ผลลัพธ์ตัวอย่าง_YOLO26/ .. ภาพผลลัพธ์จริงจาก YOLO26 ทั้ง 5 งาน ใช้เปิดโชว์ตอนแนะนำ
    คลิปวิดีโอ/ ...................... คลิปสำหรับ Lab 10 และทดสอบ YOLO-Detector (เลือก "ไฟล์วิดีโอ...")
    คลิปวิดีโอ/ผลลัพธ์ตัวอย่าง/ ........ คลิปที่ผ่าน YOLO26 แล้ว (มีกรอบ) ใช้เปิดโชว์ได้ทันทีโดยไม่ต้องรัน

05_โมเดลสำรอง_offline/
    yolo26n.pt, yolo26n-seg.pt, yolo26n-cls.pt, yolo26n-pose.pt, yolo26n-obb.pt
    ใช้เมื่ออินเทอร์เน็ตในห้องช้า: เปิดกับ YOLO-Detector ได้ทันที หรืออัปโหลดเข้า Colab

99_ไฟล์ต้นฉบับ/
    v6/ ............ build_slides.py (แก้เนื้อหาเอกสารแล้วรันเพื่อสร้าง PDF ใหม่), gen_figs.py (สร้างภาพประกอบ),
                     make_notebooks.py (สร้าง notebook), img/ (ภาพทั้งหมดในเอกสาร)
    realtime_app/ .. yolo_detector.py + build_exe.bat (ซอร์สโค้ดโปรแกรม YOLO-Detector)


เช็กลิสต์ก่อนวันสอน
-------------------
[ ] แจก YOLO-Detector-v1.0-win64.zip ให้ผู้เรียนดาวน์โหลดและแตกไฟล์ก่อนวันเรียน (ไฟล์ 260 MB)
[ ] ลองเปิด YOLO-Detector.exe บนเครื่องในห้อง lab อย่างน้อย 1 เครื่อง (Windows อาจขึ้น SmartScreen -> More info -> Run anyway)
[ ] ผู้เรียนมีบัญชี Gmail และสมัคร Roboflow (แผนฟรี Core Plan) ไว้ล่วงหน้า
[ ] ลองทำ Workshop เต็ม 1 รอบบน Colab บัญชีฟรี (ภาพหน้าจอ Colab ในเอกสารถ่ายจากบัญชี Colab Pro ตัวเลือก GPU จะมากกว่าบัญชีฟรี)
[ ] เตรียมภาพ/คลิปในโฟลเดอร์ 04 ไว้ใน USB หรือ Google Drive เผื่ออินเทอร์เน็ตช้า

ข้อควรรู้
--------
- Gemini ใน Colab อาจเขียน yolov8n.pt แทน yolo26n.pt (เกิดขึ้นจริงตอนทำเอกสาร หน้า 53-54) ให้ผู้เรียนตรวจโค้ดก่อนกด Accept & Run
- Roboflow แผนฟรีสร้างได้เฉพาะโปรเจกต์ Public และการสร้าง Version / Auto Label ใช้ credit (10 credit ต่อเดือน)
- กด Add to Dataset ทีละภาพ ภาพจะเข้า Train 100% ต้องแบ่ง Valid ประมาณ 20% ตอนสร้าง Version มิฉะนั้นฝึกไม่ได้
- Roboflow มี export format "YOLO26" ให้เลือกโดยตรงแล้ว
- คลิป ผลลัพธ์ตัวอย่าง/detect_car_มุมบน_โมเดลทายผิด.mp4 : โมเดลพื้นฐานทายรถที่ถ่ายจากมุมบนเป็น "cell phone"
  ใช้ชวนผู้เรียนวิเคราะห์ว่าทำไมผิด (มุมกล้องต่างจากภาพที่ใช้ฝึก) และเป็นเหตุผลที่ต้องฝึกโมเดลด้วยข้อมูลของเราเอง
- โปรเจกต์ yolo26-demo ใน Roboflow และ notebook yolo26_lab.ipynb / Untitled3.ipynb ใน Google Drive เป็นของที่สร้างไว้ตอนถ่ายภาพหน้าจอ ลบได้

ที่มาและสัญญาอนุญาตของสื่อตัวอย่าง
-----------------------------------
- คลิป *.mp4 : Intel IoT DevKit sample-videos (https://github.com/intel-iot-devkit/sample-videos) สัญญาอนุญาต CC BY 4.0
- pedestrians_vtest.avi, fruits.jpg, apple.jpg, orange.jpg, smarties.png, messi5.jpg, basketball1.png :
  OpenCV samples/data (https://github.com/opencv/opencv/tree/4.x/samples/data)
- bus.jpg, zidane.jpg, boats.jpg : Ultralytics assets (https://github.com/ultralytics/ultralytics, https://ultralytics.com/images/)
- โมเดล yolo26n*.pt : Ultralytics (สัญญาอนุญาต AGPL-3.0)
ใช้เพื่อการเรียนการสอน หากเผยแพร่ต่อให้ระบุที่มาตามด้านบน
