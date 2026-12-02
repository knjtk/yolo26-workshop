"""Build the v6 handout (HTML slides, 4:3) -> render to PDF with headless Chrome.

Run:  python build_slides.py      (writes yoloee_v6.html and yoloee_v6.pdf)
Edit the CONTENT section below to change slides.
"""
import html
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_HTML = ROOT / "yoloee_v6.html"
OUT_PDF = ROOT / "yoloee_v6.pdf"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

SLIDES = []
SECTION = {"label": "", "color": "#c5e3f3"}


# ---------------------------------------------------------------- helpers
def esc(t):
    return html.escape(t, quote=False)


def code(src, size=None):
    """Code block with light highlighting of comments and strings."""
    out = []
    for line in src.strip("\n").split("\n"):
        e = esc(line)
        e = re.sub(r"(&quot;|\")(.*?)(\")", r'<span class="s">"\2"</span>', e)
        e = re.sub(r"('.*?')", r'<span class="s">\1</span>', e)
        m = re.search(r"(^|\s)#", e)
        if m and '<span class="s">' not in e[: m.start()].split("</span>")[-1]:
            e = e[: m.start()] + f'<span class="c">{e[m.start():]}</span>'
        out.append(e)
    style = f' style="font-size:{size/32*1.08:.3f}em"' if size else ""
    return f'<pre class="code"{style}>' + "\n".join(out) + "</pre>"


def prompt(text, title="Prompt สำหรับ Gemini"):
    return f'<div class="prompt"><div class="ptag">✦ {title}</div>{text}</div>'


def tip(text, kind="tip"):
    icon = {"tip": "💡", "warn": "⚠️", "note": "📌", "ok": "✅"}[kind]
    return f'<div class="box {kind}"><span class="ic">{icon}</span><div>{text}</div></div>'


def ph(text, h=300):
    return f'<div class="ph" style="height:{h}px"><div>📷 แทรกภาพหน้าจอ</div><b>{text}</b></div>'


def img(path, h=None, w=None, cap=None, cls=""):
    st = []
    if h: st.append(f"max-height:{h}px")
    if w: st.append(f"max-width:{w}px")
    s = f' style="{";".join(st)}"' if st else ""
    c = f'<div class="cap">{cap}</div>' if cap else ""
    return f'<figure class="{cls}"><img src="{path}"{s}>{c}</figure>'


def ul(*items, cls=""):
    lis = "".join(f"<li>{i}</li>" for i in items)
    return f'<ul class="{cls}">{lis}</ul>'


def ol(*items):
    return "<ol>" + "".join(f"<li>{i}</li>" for i in items) + "</ol>"


def cols(*parts, ratio=None):
    ratio = ratio or [1] * len(parts)
    inner = "".join(f'<div style="flex:{r}">{p}</div>' for p, r in zip(parts, ratio))
    return f'<div class="cols">{inner}</div>'


def section(label, color):
    SECTION["label"], SECTION["color"] = label, color


def slide(title=None, body="", src=None, style="bar", extra_cls=""):
    SLIDES.append(dict(title=title, body=body, src=src, style=style, cls=extra_cls,
                       label=SECTION["label"], color=SECTION["color"]))


def cover_slide(part, title, sub, color, items=()):
    lis = "".join(f"<li>{i}</li>" for i in items)
    body = (f'<div class="cover" style="background:{color}"><div class="pnum">{part}</div>'
            f'<div class="ptitle">{title}</div><div class="psub">{sub}</div></div>'
            + (f'<ul class="toc">{lis}</ul>' if lis else ""))
    SLIDES.append(dict(title=None, body=body, src=None, style="none", cls="sec", label="", color=color))


def lab(num, title, ptext, src, explain, result=None, rh=250, code_size=None):
    """Standard vibe-coding lab slide: prompt + reference code + explanation (+ result image)."""
    left = '<div class="lbl">โค้ดตัวอย่าง (ใช้เทียบ ถ้าโค้ดจาก Gemini รันไม่ผ่าน)</div>' + code(src, code_size)
    right = '<div class="lbl">อธิบาย</div>' + explain
    if result:
        right += img(result, h=rh)
    slide(f"Lab {num} : {title}", prompt(ptext) + cols(left, right, ratio=[1.5, 1]))


# ---------------------------------------------------------------- CONTENT
# ===== cover =====
SLIDES.append(dict(title=None, style="none", cls="title-slide", label="", color="", src="ที่มารูปภาพ : https://www.canva.com/ (PRO)", body="""
<div class="tbox1"><div class="t1">โครงการวิศวะไฟฟ้าสร้างสรรค์เสริมปัญญา</div>
<div class="t2">การใช้ YOLO สำหรับการตรวจจับวัตถุในรูปภาพ</div>
<div class="t3">ทฤษฎีภาพดิจิทัล + ลงมือทำแบบ Vibe Coding ด้วย YOLO26</div></div>
<div class="tbox2">
<div>วิทยากรโดย</div>
<div>อาจารย์ ดร.โสภณ ผู้มีจรรยา และ รุ่นพี่ ป.โท</div>
<div>ภาควิชาวิศวกรรมไฟฟ้า</div>
<div>คณะวิศวกรรมศาสตร์และเทคโนโลยีอุตสาหกรรม มหาวิทยาลัยศิลปากร</div>
<div class="link" style="margin-top:28px"><img src="img/python.png" class="py">YOLO26<img src="img/python.png" class="py"></div>
</div>
<div class="ver">( ฉบับปรับปรุงครั้งที่ 6 )</div>
"""))

section("แนะนำ", "#c5e3f3")
slide("สิ่งที่ต้องเตรียมก่อนเรียน", cols(ul(
    "<b>โน้ตบุ๊ก Windows</b> ที่มีกล้องเว็บแคม (ไม่ต้องติดตั้ง Python)",
    "<b>บัญชี Gmail</b> สำหรับใช้ Google Colab และ Google Drive",
    "<b>บัญชี Roboflow</b> สมัครฟรีที่ roboflow.com (ใช้ Gmail สมัครได้)",
    "<b>โทรศัพท์มือถือ</b> สำหรับถ่ายรูปทำชุดข้อมูล",
    "<b>วัตถุ 2–3 ชนิด</b> ที่อยากให้ AI รู้จัก เช่น ปากกา ยางลบ ตุ๊กตา",
    "<b>โปรแกรม YOLO-Detector</b> (ไฟล์ zip ประมาณ 260 MB) รับจากผู้สอน แล้วแตกไฟล์ไว้ก่อน",
), tip("ทุกอย่างในคอร์สนี้ทำผ่าน <b>เว็บเบราว์เซอร์</b> (Chrome แนะนำ) ยกเว้นขั้นตอนสุดท้ายที่ใช้โปรแกรม YOLO-Detector", "note"), ratio=[1.6, 1]))

slide("YOLO คืออะไร", ul(
    "<b>YOLO (You Only Look Once)</b> เป็นโมเดลโครงข่ายประสาทเทียมแบบ Convolutional Neural Network (CNN) "
    "สร้างโดย Joseph Redmon ขณะเป็นนักศึกษาที่มหาวิทยาลัยวอชิงตัน ในปี 2015",
    "YOLO เป็นโมเดล <b>ตรวจจับวัตถุ (Object Detection)</b> ที่ <b>มองภาพเพียงครั้งเดียว</b> "
    "แล้วบอกได้ทันทีว่า <u>มีอะไร</u> อยู่ <u>ตรงไหน</u> ในภาพ (Bounding box)",
    "เพราะมองครั้งเดียว จึง <b>เร็วมาก</b> ใช้กับกล้องแบบ realtime ได้ เช่น รถยนต์ไร้คนขับ กล้องวงจรปิด หุ่นยนต์",
) + img("img/old/p4.png", h=230, cap="แบ่งภาพเป็นตาราง → ทายกรอบจำนวนมากพร้อมกัน → เหลือกรอบที่ดีที่สุด"),
    src="ที่มารูปภาพ : https://www.analyticsvidhya.com/blog/2022/07/yolo-an-ultimate-solution-to-object-detection-and-classification/")

slide("YOLO : You Only Look Once", img("img/old/p3.png", h=560), style="center",
      src="ที่มารูปภาพ : https://www.ultralytics.com/blog/how-to-use-ultralytics-yolo11-for-instance-segmentation")

slide("YOLO Timeline", """
<div class="timeline">
<div class="ty" style="background:#f0c8ea">2015<span>YOLO 1</span></div>
<div class="ty" style="background:#c8e6f5">2016<span>YOLO 2</span></div>
<div class="ty" style="background:#dce9f7">2018<span>YOLO 3</span></div>
<div class="ty" style="background:#c8f0c8">2020<span>YOLO 4, 5</span></div>
<div class="ty" style="background:#fff6b8">2022<span>YOLO 6, 7</span></div>
<div class="ty" style="background:#fde0d0">2023<span>YOLO 8</span></div>
<div class="ty" style="background:#ffc8c8">2024<span>YOLO 9, 10, 11</span></div>
<div class="ty" style="background:#dddddd">2025<span>YOLO 12</span></div>
<div class="ty now" style="background:#b5e0a8">2026<span>★ YOLO26</span></div>
</div>
""" + tip("คอร์สนี้ใช้ <b>YOLO26</b> รุ่นล่าสุดของ Ultralytics (ออกต้นปี 2026) "
          "แต่วิธีใช้เหมือน YOLO8 / YOLO11 ทุกอย่าง แค่เปลี่ยนชื่อไฟล์โมเดล", "note"))

slide("YOLO26 มีอะไรใหม่", cols(ul(
    "<b>ไม่ต้องใช้ NMS</b> (End-to-End) โมเดลส่งกรอบสุดท้ายออกมาเลย ไม่ต้องคัดกรอบซ้ำทีหลัง (อธิบาย NMS ใน Part 1)",
    "<b>เร็วขึ้นบน CPU</b> Ultralytics ระบุว่าเร็วขึ้นสูงสุดราว 43% เมื่อเทียบกับรุ่นก่อน เหมาะกับโน้ตบุ๊กที่ไม่มีการ์ดจอ",
    "<b>ตรวจวัตถุเล็กได้ดีขึ้น</b> จากการปรับวิธีฝึก (loss) ใหม่",
    "<b>ทำได้ 5 งาน</b> เหมือนเดิม: Detect, Segment, Classify, Pose, OBB",
), """<table class="tbl"><tr><th>ไฟล์โมเดล</th><th>ขนาด</th><th>เหมาะกับ</th></tr>
<tr><td>yolo26<b>n</b>.pt</td><td>nano (เล็กสุด)</td><td>CPU, realtime ✔</td></tr>
<tr><td>yolo26<b>s</b>.pt</td><td>small</td><td>CPU แรง ๆ</td></tr>
<tr><td>yolo26<b>m</b>.pt</td><td>medium</td><td>มีการ์ดจอ</td></tr>
<tr><td>yolo26<b>l</b>.pt</td><td>large</td><td>การ์ดจอแรง</td></tr>
<tr><td>yolo26<b>x</b>.pt</td><td>extra large</td><td>แม่นสุด ช้าสุด</td></tr></table>"""
    + tip("ในคอร์สใช้ <b>yolo26n</b> ทั้งหมด", "tip"), ratio=[1.25, 1]),
    src="ที่มาข้อมูล : https://docs.ultralytics.com/models/yolo26/")

slide("Ultralytics คืออะไร", ul(
    "<b>อัลตราไลติกส์ (Ultralytics)</b> เป็นบริษัทที่พัฒนาเครื่องมือและโมเดลสำหรับวิเคราะห์ภาพและวิดีโอ "
    "เป็นผู้พัฒนา YOLOv5, YOLOv8, YOLO11 และ YOLO26",
    "มีไลบรารีภาษา Python ชื่อ <code>ultralytics</code> ที่ใช้งานง่ายมาก เพียง 3 บรรทัดก็ตรวจจับวัตถุได้",
) + code('''from ultralytics import YOLO
model = YOLO("yolo26n.pt")                 # โหลดโมเดล
model("https://ultralytics.com/images/bus.jpg")[0].show()   # ตรวจจับ + แสดงผล''')
    + tip("ใน Part 2 เราจะไม่พิมพ์โค้ดเอง แต่จะ <b>สั่งให้ AI (Gemini) เขียนโค้ดด้วยไลบรารีนี้ให้</b> เรียกว่า Vibe Coding", "tip"),
    src="ที่มารูปภาพ : https://www.ultralytics.com/brand")

slide("งาน 5 แบบที่ YOLO26 ทำได้", """<div class="grid5">
<div><img src="img/fig/res_detect_bus.jpg"><b>Detect</b><br>ตรวจจับ + ตีกรอบ</div>
<div><img src="img/fig/res_seg_bus.jpg"><b>Segment</b><br>ระบายพื้นที่วัตถุ</div>
<div><img src="img/fig/res_cls_bus.jpg"><b>Classify</b><br>บอกว่าภาพคืออะไร</div>
<div><img src="img/fig/res_pose_bus.jpg"><b>Pose</b><br>หาท่าทางร่างกาย</div>
<div><img src="img/fig/res_obb_boats.jpg" style="height:190px;object-fit:cover"><b>OBB</b><br>กรอบหมุนได้</div>
</div>""" + tip("ภาพทั้งหมดในหน้านี้สร้างจากโมเดล yolo26n จริง (n = รุ่นเล็กสุด) ด้วยค่าเริ่มต้น", "note"))

slide("YOLO Object Detection", cols(img("img/fig/res_detect_zidane.jpg", h=330),
    ul("บอกว่า <b>มีวัตถุอะไร</b> (class)", "อยู่ <b>ตรงไหน</b> (กรอบสี่เหลี่ยม)", "<b>มั่นใจแค่ไหน</b> (confidence 0–1)",
       "โมเดลพื้นฐานรู้จัก <b>80 ชนิด</b> เช่น คน รถ หมา แมว ขวด โทรศัพท์"), ratio=[1.5, 1]), style="center")
slide("YOLO Image Segmentation", cols(img("img/fig/res_seg_bus.jpg", h=520),
    ul("ระบายสี <b>ทุกพิกเซล</b> ที่เป็นวัตถุ ไม่ใช่แค่กรอบ", "ได้รูปร่างวัตถุละเอียดกว่า Detect",
       "ใช้ทำ green screen, วัดพื้นที่, แยกวัตถุออกจากฉากหลัง"), ratio=[1, 1.1]), style="center")
slide("YOLO Image Classification", cols(img("img/fig/res_cls_bus.jpg", h=520),
    ul("บอกว่า <b>ทั้งภาพ</b> คืออะไร (ไม่บอกตำแหน่ง)", "ให้คำตอบหลายอันดับ พร้อมความมั่นใจ (Top-5)",
       "โมเดลพื้นฐานรู้จัก <b>1,000 ชนิด</b> (ImageNet)", "ตัวอย่าง: minibus 0.52 ถูกต้องเพราะเป็นรถบัสเล็ก"), ratio=[1, 1.1]), style="center")
slide("YOLO Pose Estimation", cols(img("img/fig/res_pose_zidane.jpg", h=330),
    ul("หา <b>จุดสำคัญ 17 จุด</b> บนร่างกาย (keypoints)", "เช่น ตา จมูก หู ไหล่ ศอก ข้อมือ สะโพก เข่า ข้อเท้า",
       "ใช้ตรวจท่าออกกำลังกาย ยกมือ ล้ม"), ratio=[1.5, 1]), style="center")
slide("YOLO Oriented Bounding Box (OBB)", cols(img("img/fig/res_obb_boats.jpg", h=300),
    ul("กรอบที่ <b>หมุนเอียงได้</b> ตามแนววัตถุ", "เหมาะกับภาพมุมสูง เช่น ภาพดาวเทียม โดรน",
       "ตัวอย่างนี้เจอเรือ 171 ลำ"), ratio=[1.6, 1]), style="center")

slide("โมเดลอื่น ๆ ใน Ultralytics", """<div class="grid3">
<div><img src="img/old/p9.png"><b>SAM / FastSAM / MobileSAM</b><br>แบ่งทุกอย่างในภาพ โดยไม่ต้องฝึก</div>
<div><img src="img/old/p17.png"><b>YOLO-World</b><br>พิมพ์ชื่อวัตถุเป็นข้อความ แล้วหาได้เลย</div>
<div><img src="img/old/p18.png"><b>YOLO-E</b><br>หาวัตถุจากข้อความหรือภาพตัวอย่าง</div>
</div>""", src="ที่มารูปภาพ : https://viso.ai/ , https://encord.com/blog/yolo-world-object-detection/ , https://docs.ultralytics.com/")

# ===== PART 1 =====
cover_slide("PART 1", "ทฤษฎีพื้นฐาน Image Processing", "คอมพิวเตอร์มองเห็นภาพได้อย่างไร",
            "#f6c19f", ["1.1 ภาพดิจิทัลคืออะไร", "1.2 คอมพิวเตอร์เรียนรู้ภาพอย่างไร", "1.3 คำศัพท์ของ YOLO ที่ต้องรู้"])

section("PART 1 · ทฤษฎี", "#fbd9c4")
slide("Computer Vision คืออะไร", cols(ul(
    "<b>Computer Vision</b> คือการทำให้คอมพิวเตอร์ <b>“เข้าใจ”</b> ภาพและวิดีโอเหมือนที่คนเข้าใจ",
    "<b>คน</b> มองภาพแล้วรู้ทันทีว่าเป็นรถบัส มีคนยืน 4 คน",
    "<b>คอมพิวเตอร์</b> เห็นแค่ <b>ตารางตัวเลขจำนวนมาก</b> ต้องเรียนรู้เองว่าตัวเลขแบบไหนคือ “คน”",
    "<b>Image Processing</b> คือการนำตัวเลขเหล่านั้นมาคำนวณ เช่น ทำภาพให้ชัดขึ้น หาขอบ แยกสี",
), """<div class="vs"><div class="vsbox">👀 คนเห็น<br><img src="img/src/bus.jpg"></div>
<div class="vsarrow">vs</div><div class="vsbox">💻 คอมพิวเตอร์เห็น<br><div class="nums">11 19 26 28 33 44 106 154<br>10 12 14 16 21 21 69 122<br>10 11 12 13 42 28 51 91<br>11 13 18 21 33 33 66 117<br>10 11 16 21 20 35 78 128<br>10 10 13 18 32 48 78 99<br>18 18 24 30 36 56 90 104<br>36 37 45 53 51 74 111 120<br>...</div></div></div>""", ratio=[1.2, 1]))

slide("1.1 พิกเซล (Pixel) : จุดเล็ก ๆ ที่ประกอบเป็นภาพ",
      img("img/fig/pixel_zoom.png", h=330) + ul(
          "ภาพดิจิทัลคือ <b>ตาราง</b> ของจุดสี่เหลี่ยมเล็ก ๆ เรียกว่า <b>พิกเซล (Pixel = Picture Element)</b>",
          "แต่ละพิกเซลเก็บ <b>ตัวเลข</b> ที่บอกความสว่าง/สี ค่าอยู่ระหว่าง <b>0 ถึง 255</b>",
          "ซูมภาพมาก ๆ จะเห็นเป็นช่อง ๆ แบบนี้ (เหมือนภาพในเกม Minecraft)"))

slide("ความละเอียดของภาพ (Resolution)", img("img/fig/resolution.png", h=330) + ul(
    "ความละเอียด = <b>กว้าง × สูง</b> (หน่วยพิกเซล) พิกเซลน้อย → ภาพแตก, พิกเซลมาก → ภาพชัดแต่ไฟล์ใหญ่ คำนวณช้า",
    "YOLO มักย่อภาพเป็น <b>640 × 640</b> ก่อนประมวลผล (ค่า <code>imgsz=640</code>)")
      + tip("กล้องมือถือ 12 ล้านพิกเซล = ภาพประมาณ 4000 × 3000 = 12,000,000 พิกเซล", "note"))

slide("ภาพสี : ผสมจากแสง 3 สี (RGB)", img("img/fig/color_mix.png", h=200) + ul(
    "ทุกสีบนจอเกิดจากการผสมแสง <b style='color:#d00'>แดง (R)</b> <b style='color:#080'>เขียว (G)</b> <b style='color:#00c'>น้ำเงิน (B)</b>",
    "แต่ละสีมีค่า 0 (ไม่มีแสง) ถึง 255 (แสงเต็มที่) → 1 พิกเซลจึงมี <b>3 ตัวเลข</b> เช่น ส้ม = (255, 140, 0)",
    "ผสมได้ 256 × 256 × 256 = <b>16.7 ล้านสี</b>",
) + tip("ไลบรารี OpenCV เก็บสีเรียงเป็น <b>B, G, R</b> (กลับด้าน) ถ้าภาพออกมาสีเพี้ยน ฟ้ากลายเป็นส้ม แปลว่าสลับช่องสีอยู่", "warn"))

slide("แยกช่องสี R, G, B ของภาพจริง", img("img/fig/rgb_channels.png", h=250) + ul(
    "ภาพสี 1 ภาพ = <b>3 ชั้น (channel)</b> ซ้อนกัน แต่ละชั้นเป็นตารางตัวเลขของสีนั้น",
    "บริเวณที่สีเข้มในช่อง R แปลว่ามีสีแดงมาก เช่น ฉากหลังสีแดง",
    "ขนาดข้อมูลของภาพ = กว้าง × สูง × 3 ช่องสี"))

slide("ภาพขาวดำ (Grayscale)", img("img/fig/grayscale.png", h=330) + ul(
    "เก็บเพียง <b>1 ตัวเลขต่อพิกเซล</b> คือความสว่าง (0 = ดำ, 255 = ขาว)",
    "ข้อมูลน้อยกว่าภาพสี 3 เท่า → ประมวลผลเร็ว นิยมใช้ตอนหาขอบหรือรูปทรง"))

slide("ลองคิด : ภาพ 1 ภาพมีตัวเลขกี่ตัว", """
<div class="calc">
<div class="crow"><span>ภาพสีขนาด 640 × 480</span><b>640 × 480 × 3 = 921,600 ตัวเลข</b></div>
<div class="crow"><span>วิดีโอ 1 วินาที (30 ภาพ)</span><b>921,600 × 30 = 27,648,000 ตัวเลข</b></div>
<div class="crow"><span>วิดีโอ 1 นาที</span><b>มากกว่า 1,600 ล้านตัวเลข!</b></div>
</div>""" + ul(
    "<b>วิดีโอ</b> คือภาพนิ่งหลายภาพเรียงต่อกัน แต่ละภาพเรียกว่า <b>เฟรม (frame)</b>",
    "<b>FPS (Frames Per Second)</b> = จำนวนเฟรมที่ประมวลผลได้ใน 1 วินาที ยิ่งสูงยิ่งลื่น (มากกว่า 15 FPS ถือว่า realtime)",
    "นี่คือเหตุผลที่โมเดลต้อง <b>เร็ว</b> และ YOLO จึงเป็นที่นิยม"))

slide("พิกัดในภาพ (Image Coordinates)", cols(img("img/fig/coordinates.png", h=560), ul(
    "จุด <b>(0, 0)</b> อยู่ที่ <b>มุมบนซ้าย</b> (ต่างจากกราฟคณิตศาสตร์!)",
    "<b>x</b> เพิ่มขึ้นเมื่อไปทาง <b>ขวา</b>",
    "<b>y</b> เพิ่มขึ้นเมื่อลง <b>ล่าง</b>",
    "กรอบวัตถุ (bounding box) บอกด้วย 2 จุด: มุมบนซ้าย <b>(x1, y1)</b> และมุมล่างขวา <b>(x2, y2)</b>",
    "ความกว้างกรอบ = x2 − x1<br>ความสูงกรอบ = y2 − y1"), ratio=[1, 1]))

slide("ทบทวน 1.1 : ตอบคำถาม", ol(
    "ภาพขาวดำขนาด 100 × 100 มีพิกเซลกี่จุด และเก็บตัวเลขกี่ตัว?",
    "พิกเซลสี (0, 0, 0) และ (255, 255, 255) คือสีอะไร?",
    "ถ้าพิกเซลหนึ่งอยู่ที่ x = 50, y = 10 มันอยู่ใกล้ขอบบนหรือขอบล่างของภาพ?",
    "ทำไมภาพความละเอียดสูงมาก ๆ จึงทำให้โมเดลทำงานช้าลง?",
) + '<div class="ans">เฉลย: 1) 10,000 จุด / 10,000 ตัว  2) ดำ / ขาว  3) ขอบบน  4) มีตัวเลขให้คำนวณมากขึ้น</div>')

slide("1.2 ประมวลผลภาพแบบเขียนกฎ vs ให้ AI เรียนรู้", cols(
    '<div class="card"><h3>แบบเดิม: เขียนกฎเอง</h3>' + ul(
        "คนคิดกฎ เช่น “ถ้าสีแดงมาก + เป็นวงกลม = แอปเปิล”",
        "ใช้ได้กับงานง่าย ๆ แสงคงที่",
        "เปลี่ยนแสง เปลี่ยนมุม → <b>พัง</b>",
        "ต้องเขียนกฎใหม่ทุกวัตถุ") + "</div>",
    '<div class="card green"><h3>แบบ AI: ให้เรียนรู้จากตัวอย่าง</h3>' + ul(
        "คนเตรียม <b>ภาพตัวอย่าง + เฉลย</b>",
        "คอมพิวเตอร์ <b>หากฎเอง</b> จากตัวอย่างนับร้อยนับพัน",
        "ทนต่อแสง มุม ขนาด ที่เปลี่ยนไป",
        "อยากให้รู้จักวัตถุใหม่ → เพิ่มภาพตัวอย่าง") + "</div>")
      + tip("YOLO เป็นแบบ AI (Deep Learning) แต่ข้างในยังใช้หลัก Image Processing คือ <b>Filter</b>", "note"))

slide("Filter : แว่นขยายที่ส่องหาลวดลาย", img("img/fig/conv_grid.png", h=300) + ul(
    "<b>Filter (หรือ kernel)</b> คือตารางตัวเลขเล็ก ๆ เช่น 3 × 3 ที่เลื่อนไปทั่วภาพทีละช่อง",
    "ในแต่ละตำแหน่ง: นำตัวเลขที่ซ้อนกันมา <b>คูณกันแล้วบวกทั้งหมด</b> ได้ 1 ค่า (เรียกว่า <b>Convolution</b>)",
    "Filter ในตัวอย่างหา <b>ขอบแนวตั้ง</b>: บริเวณที่ซ้าย-ขวาสีต่างกันจะได้ค่าสูง (570) บริเวณสีเรียบได้ 0"))

slide("Filter แต่ละแบบให้ผลต่างกัน", img("img/fig/filters_real.png", h=300) + ul(
    "เปลี่ยนตัวเลขใน filter = เปลี่ยนสิ่งที่ filter “มองหา”",
    "<b>เบลอ</b>: เฉลี่ยค่ารอบ ๆ   <b>เพิ่มความคม</b>: เน้นความต่าง   <b>หาขอบ</b>: หาที่สีเปลี่ยนเร็ว",
    "แอปแต่งรูปในมือถือก็ใช้ filter แบบนี้",
) + tip("ความลับของ AI: <b>คนไม่ได้กำหนดตัวเลขใน filter เอง</b> แต่ให้ AI ค่อย ๆ ปรับตัวเลขเองระหว่างฝึก", "tip"))

slide("CNN : ซ้อน filter หลายชั้น จากง่ายไปยาก", """
<div class="flow">
<div class="fbox">ภาพ<br><small>ตัวเลขพิกเซล</small></div><div class="farr">➜</div>
<div class="fbox c1">ชั้นแรก<br><small>ขอบ เส้น มุม</small></div><div class="farr">➜</div>
<div class="fbox c2">ชั้นกลาง<br><small>วงกลม ลวดลาย</small></div><div class="farr">➜</div>
<div class="fbox c3">ชั้นลึก<br><small>ตา ล้อ หน้าต่าง</small></div><div class="farr">➜</div>
<div class="fbox c4">คำตอบ<br><small>person 0.87</small></div>
</div>""" + ul(
    "<b>CNN (Convolutional Neural Network)</b> = นำ filter มาซ้อนกันหลายสิบชั้น",
    "ชั้นต้น ๆ เห็นของง่าย (ขอบ) → ชั้นถัดไปนำมารวมเป็นรูปทรง → ชั้นลึกรวมเป็นส่วนของวัตถุ",
    "เหมือนการอ่านหนังสือ: ตัวอักษร → คำ → ประโยค → เข้าใจเรื่อง",
    "YOLO26n มี filter รวมกันกว่า <b>2 ล้านตัวเลข</b> (parameters) ที่ได้จากการฝึก",
))

slide("ข้างในของ YOLO26 จริง ๆ", cols(img("img/fig/feature_maps.png", h=560), ul(
    "ภาพนี้ดึงผลลัพธ์จาก <b>ชั้นต่าง ๆ ของ yolo26n จริง</b> (สว่าง = filter ตอบสนองมาก)",
    "ชั้นแรก: ยังเห็นภาพชัด เน้นขอบ",
    "ชั้นลึก: ภาพเล็กลง (เช่น 30 × 40) แต่ละจุด “สรุป” ว่าบริเวณนั้นมีอะไร",
    "คนอ่านไม่ออก แต่โมเดลใช้ข้อมูลนี้ตัดสินใจ"), ratio=[1.25, 1]))

slide("การฝึกโมเดล (Training) = การทำแบบฝึกหัด", """
<div class="loop">
<div class="lbx">① ดูภาพตัวอย่าง</div><div class="larr">➜</div>
<div class="lbx">② ทายคำตอบ<br><small>กรอบ + ชื่อวัตถุ</small></div><div class="larr">➜</div>
<div class="lbx">③ เทียบกับเฉลย<br><small>ผิดมากแค่ไหน = loss</small></div><div class="larr">➜</div>
<div class="lbx">④ ปรับตัวเลขใน filter<br><small>ให้ผิดน้อยลง</small></div>
</div><div class="loopback">↻ ทำซ้ำหลายพันครั้ง จนทายได้แม่น</div>""" + ul(
    "<b>Label (ป้ายกำกับ / เฉลย)</b> คือสิ่งที่คนบอก AI ว่าในภาพมีอะไรอยู่ตรงไหน → ใน Workshop เราจะทำเองบน Roboflow",
    "<b>Loss</b> คือคะแนนความผิด ยิ่งน้อยยิ่งดี เราจะเห็นกราฟ loss ลดลงระหว่างฝึก",
    "ข้อมูลยิ่งเยอะ ยิ่งหลากหลาย → โมเดลยิ่งเก่ง"))

slide("แบ่งข้อมูลเป็น 3 ชุด (Train / Valid / Test)", """
<div class="split"><div style="flex:70;background:#7cc576">Train 70%<br><small>แบบฝึกหัด</small></div>
<div style="flex:20;background:#f6c343">Valid 20%<br><small>ข้อสอบย่อย</small></div>
<div style="flex:10;background:#e9806e">Test 10%<br><small>สอบจริง</small></div></div>""" + ul(
    "<b>Train</b>: ภาพที่โมเดลใช้เรียน (ดูเฉลยได้)",
    "<b>Valid (Validation)</b>: ภาพที่ใช้วัดผลระหว่างเรียน โมเดลไม่ได้เรียนจากภาพชุดนี้",
    "<b>Test</b>: ภาพที่เก็บไว้ทดสอบครั้งสุดท้าย",
    "ถ้าวัดผลด้วยภาพที่เคยเรียนแล้ว ก็เหมือน <b>ออกข้อสอบซ้ำกับแบบฝึกหัด</b> คะแนนจะสูงเกินจริง",
) + tip("Roboflow แบ่งข้อมูล 3 ชุดนี้ให้อัตโนมัติ", "tip"))

slide("Epoch และ Batch", cols(ul(
    "<b>Epoch</b> = โมเดลได้เรียนภาพ <b>ครบทุกภาพ 1 รอบ</b>",
    "ตั้ง <code>epochs=100</code> = เรียนซ้ำ 100 รอบ",
    "<b>Batch</b> = จำนวนภาพที่เรียนพร้อมกันใน 1 ครั้ง",
    "ตั้ง <code>batch=16</code> = ทีละ 16 ภาพ (การ์ดจอมีหน่วยความจำมาก ใส่ได้มาก)",
    "ตัวอย่าง: มี 160 ภาพ, batch 16 → 1 epoch ปรับโมเดล 10 ครั้ง",
), """<div class="card"><h3>เปรียบเทียบ</h3>
<p>อ่านหนังสือทั้งเล่ม 1 จบ = 1 epoch</p>
<p>อ่านทีละ 16 หน้าแล้วสรุป = batch 16</p>
<p>epoch น้อยไป → ยังไม่เข้าใจ<br>epoch มากไป → <b>ท่องจำ</b> (ดูหน้าถัดไป)</p></div>""", ratio=[1.4, 1]))

slide("Overfitting : ท่องจำ แต่ไม่เข้าใจ", cols(ul(
    "<b>Overfitting</b> คือโมเดลจำภาพฝึกได้เป๊ะ แต่เจอภาพใหม่ทายผิด",
    "เหมือนนักเรียนท่องข้อสอบเก่า พอข้อสอบเปลี่ยนนิดเดียวก็ทำไม่ได้",
    "สังเกตจากกราฟ: loss ของ <b>train ลดลงเรื่อย ๆ</b> แต่ loss ของ <b>valid กลับเพิ่มขึ้น</b>",
), '<div class="card green"><h3>วิธีป้องกัน</h3>' + ul(
    "ถ่ายภาพให้ <b>หลากหลาย</b>: มุม ระยะ แสง ฉากหลัง",
    "เพิ่มจำนวนภาพ",
    "ใช้ <b>Data Augmentation</b>",
    "ใช้ <code>patience</code> หยุดฝึกเมื่อไม่ดีขึ้น") + "</div>", ratio=[1.3, 1]))

slide("Data Augmentation : เพิ่มภาพโดยไม่ต้องถ่ายใหม่", img("img/fig/augment.png", h=380) + ul(
    "ดัดแปลงภาพเดิมเล็กน้อย เช่น กลับด้าน หมุน ปรับแสง เปลี่ยนโทนสี → โมเดลได้เห็นภาพแบบใหม่",
    "Ultralytics ทำให้อัตโนมัติระหว่างฝึก และ Roboflow ก็ตั้งค่าเพิ่มได้"))

slide("Pretrained Model : ไม่ต้องเริ่มจากศูนย์", cols(ul(
    "<b>yolo26n.pt</b> ถูกฝึกมาแล้วด้วยภาพกว่า 1 แสนภาพ (ชุดข้อมูล COCO) จึงรู้จัก “ขอบ รูปทรง วัตถุทั่วไป” อยู่แล้ว",
    "<b>Transfer Learning</b>: นำโมเดลที่เก่งอยู่แล้วมาฝึกต่อกับวัตถุของเรา",
    "เหมือนคนที่ขี่จักรยานเป็นแล้ว ไปหัดขี่มอเตอร์ไซค์จะเร็วกว่าคนที่ไม่เคยขี่อะไรเลย",
    "ผลคือ ใช้ภาพแค่ <b>30–50 ภาพต่อชนิด</b> ก็ได้โมเดลที่ใช้งานได้",
), tip("ใน Workshop เราจะเริ่มจาก <code>yolo26n.pt</code> เสมอ (pretrained) ไม่ได้เริ่มจากโมเดลว่างเปล่า", "tip"), ratio=[1.5, 1]))

slide("1.3 ผลลัพธ์ของ YOLO : Box + Class + Confidence", cols(img("img/fig/res_detect_zidane.jpg", h=320), """
<table class="tbl"><tr><th>ส่วน</th><th>ความหมาย</th><th>ตัวอย่าง</th></tr>
<tr><td>Bounding box</td><td>กรอบรอบวัตถุ</td><td>(x1, y1, x2, y2)</td></tr>
<tr><td>Class</td><td>ชื่อชนิดวัตถุ</td><td>person, tie</td></tr>
<tr><td>Confidence</td><td>ความมั่นใจ 0–1</td><td>0.89 = 89%</td></tr></table>""", ratio=[1, 1.1])
      + tip("confidence <b>ไม่ใช่</b> ความน่าจะเป็นที่ถูกต้องเป๊ะ เป็นคะแนนความมั่นใจของโมเดล ใช้เทียบกันว่ากรอบไหนน่าเชื่อกว่า", "note"))

slide("Label ของ YOLO เก็บเป็นไฟล์ข้อความ", cols(code("""# ไฟล์ image01.txt (1 บรรทัด = 1 วัตถุ)
0 0.178 0.601 0.237 0.468
0 0.438 0.587 0.152 0.423
5 0.502 0.405 0.988 0.564""", 22) + ul(
    "ตัวเลข 5 ตัว = <b>class x_center y_center width height</b>",
    "พิกัดเป็น <b>สัดส่วน 0–1</b> ของขนาดภาพ (ภาพย่อ/ขยาย ค่าไม่เปลี่ยน)",
    "class เป็นเลขลำดับ: 0 = person, 5 = bus"), img("img/fig/coordinates.png", h=380), ratio=[1.5, 1])
      + tip("เราไม่ต้องพิมพ์เอง Roboflow สร้างไฟล์ให้เมื่อเราวาดกรอบ", "tip"))

slide("Confidence Threshold : ตั้งเกณฑ์ความมั่นใจ", """<div class="grid3">
<div><img src="img/fig/res_conf_3.jpg"><b>conf = 0.03</b><br>เจอ 12 กรอบ (มีกรอบมั่ว)</div>
<div><img src="img/fig/res_conf_25.jpg"><b>conf = 0.25</b> (ค่าเริ่มต้น)<br>เจอ 5 กรอบ</div>
<div><img src="img/fig/res_conf_85.jpg"><b>conf = 0.85</b><br>เจอ 3 กรอบ (บางคนหายไป)</div></div>""" + ul(
    "โมเดลแสดงเฉพาะกรอบที่ confidence <b>มากกว่าหรือเท่ากับ</b> ค่าที่ตั้ง (<code>conf=</code>)",
    "ตั้งต่ำ → เจอครบแต่มีกรอบผิดปน   ตั้งสูง → แม่นแต่พลาดบางวัตถุ"))

slide("IoU (Intersection over Union) : กรอบตรงแค่ไหน", img("img/fig/iou.png", h=280) + cols(
    '<div class="formula">IoU = <span class="frac"><span>พื้นที่ซ้อนทับ</span><span>พื้นที่รวมของ 2 กรอบ</span></span></div>',
    ul("IoU = 1 → ทับกันพอดี   IoU = 0 → ไม่ทับกันเลย",
       "ปกติถือว่า <b>ทายถูก</b> เมื่อ IoU มากกว่าหรือเท่ากับ <b>0.5</b>",
       "ใช้วัดว่ากรอบที่โมเดลทายตรงกับเฉลยแค่ไหน"), ratio=[1, 1.3]))

slide("NMS (Non-Maximum Suppression) : ลบกรอบซ้ำ", cols(
    img("img/fig/nms_before.jpg", h=360, cap="ก่อน NMS: ทายซ้อนกันหลายกรอบ"),
    img("img/fig/nms_after.jpg", h=360, cap="หลัง NMS: เหลือกรอบที่มั่นใจที่สุด"),
    ul("YOLO รุ่นก่อน ๆ ทายกรอบซ้อนกันหลายกรอบต่อวัตถุ 1 ชิ้น",
       "NMS เก็บกรอบที่ confidence สูงสุด แล้ว <b>ลบกรอบที่ IoU ซ้อนมาก</b> ทิ้ง",
       "<b>YOLO26 ไม่ต้องใช้ NMS</b> โมเดลฝึกมาให้ส่งกรอบเดียวต่อวัตถุตั้งแต่แรก จึงเร็วขึ้น"), ratio=[0.75, 0.75, 1.3]))

slide("ถูก / ผิด / มองไม่เห็น (TP, FP, FN)", img("img/fig/precision_recall.png", h=260) + """
<table class="tbl"><tr><th>คำ</th><th>ความหมาย</th><th>ตัวอย่างในภาพ</th></tr>
<tr><td><b style="color:#2e7d32">TP</b> True Positive</td><td>มีจริง และโมเดลเจอ</td><td>แอปเปิล 6 ลูก</td></tr>
<tr><td><b style="color:#c62828">FP</b> False Positive</td><td>ไม่มีจริง แต่โมเดลบอกว่ามี (ทักผิด)</td><td>ส้ม 2 ลูกที่โมเดลคิดว่าเป็นแอปเปิล</td></tr>
<tr><td><b style="color:#ef6c00">FN</b> False Negative</td><td>มีจริง แต่โมเดลไม่เจอ (มองข้าม)</td><td>แอปเปิล 2 ลูกที่ไม่มีกรอบ</td></tr></table>""")

slide("Precision และ Recall", cols('<div class="card"><h3>Precision (ความแม่น)</h3>'
    '<div class="formula">= <span class="frac"><span>TP</span><span>TP + FP</span></span> = <span class="frac"><span>6</span><span>6 + 2</span></span> = 0.75</div>'
    '<p>“ที่โมเดลบอกว่าเจอ ถูกกี่ %”<br>Precision ต่ำ = <b>ทักผิดบ่อย</b></p></div>',
    '<div class="card green"><h3>Recall (ความครบ)</h3>'
    '<div class="formula">= <span class="frac"><span>TP</span><span>TP + FN</span></span> = <span class="frac"><span>6</span><span>6 + 2</span></span> = 0.75</div>'
    '<p>“ของที่มีจริง เจอครบกี่ %”<br>Recall ต่ำ = <b>มองข้ามบ่อย</b></p></div>')
    + tip("ปรับ conf สูงขึ้น → Precision มักเพิ่ม แต่ Recall ลด (เหมือนหน้า Confidence Threshold) ต้องเลือกให้เหมาะกับงาน", "tip"))

slide("mAP : คะแนนรวมของโมเดล", ul(
    "<b>AP (Average Precision)</b> = คะแนนของวัตถุ 1 ชนิด คิดจาก Precision และ Recall ที่ทุกระดับ conf",
    "<b>mAP (mean AP)</b> = ค่าเฉลี่ย AP ของ <b>ทุกชนิด</b> ค่าอยู่ระหว่าง 0–1 ยิ่งสูงยิ่งดี",
    "<b>mAP50</b> = นับว่าทายถูกเมื่อ IoU มากกว่าหรือเท่ากับ 0.5 (เกณฑ์ผ่อนปรน)",
    "<b>mAP50-95</b> = เฉลี่ยตั้งแต่ IoU 0.5 ถึง 0.95 (เกณฑ์เข้มงวด กรอบต้องตรงมาก) จึงต่ำกว่า mAP50 เสมอ",
) + """<table class="tbl"><tr><th>mAP50 ที่ได้ใน Workshop</th><th>แปลผลคร่าว ๆ</th></tr>
<tr><td>ต่ำกว่า 0.5</td><td>ยังไม่ดี ควรเพิ่มภาพ / ตรวจ label</td></tr>
<tr><td>0.5 – 0.8</td><td>ใช้งานได้</td></tr>
<tr><td>มากกว่า 0.8</td><td>ดีมาก</td></tr></table>""")

slide("สรุปคำศัพท์ Part 1", """<table class="tbl small">
<tr><th>คำ</th><th>ความหมายสั้น ๆ</th><th>คำ</th><th>ความหมายสั้น ๆ</th></tr>
<tr><td>Pixel</td><td>จุดเล็กสุดของภาพ ค่า 0–255</td><td>Epoch</td><td>เรียนครบทุกภาพ 1 รอบ</td></tr>
<tr><td>RGB</td><td>3 ช่องสี แดง เขียว น้ำเงิน</td><td>Batch</td><td>จำนวนภาพที่เรียนพร้อมกัน</td></tr>
<tr><td>Resolution</td><td>กว้าง × สูง (พิกเซล)</td><td>Overfitting</td><td>ท่องจำ ไม่เข้าใจ</td></tr>
<tr><td>Filter</td><td>ตารางตัวเลขที่ส่องหาลวดลาย</td><td>Augmentation</td><td>ดัดแปลงภาพเพิ่มความหลากหลาย</td></tr>
<tr><td>CNN</td><td>filter ซ้อนหลายชั้น</td><td>Bounding box</td><td>กรอบรอบวัตถุ</td></tr>
<tr><td>Label</td><td>เฉลยที่คนทำให้ AI</td><td>Confidence</td><td>ความมั่นใจ 0–1</td></tr>
<tr><td>Loss</td><td>คะแนนความผิด (ยิ่งน้อยยิ่งดี)</td><td>IoU</td><td>กรอบทับกันมากแค่ไหน</td></tr>
<tr><td>Train/Valid/Test</td><td>แบบฝึกหัด/สอบย่อย/สอบจริง</td><td>NMS</td><td>ลบกรอบซ้ำ (YOLO26 ไม่ต้องใช้)</td></tr>
<tr><td>Pretrained</td><td>โมเดลที่ฝึกมาแล้ว</td><td>Precision / Recall</td><td>ความแม่น / ความครบ</td></tr>
<tr><td>FPS</td><td>เฟรมต่อวินาที</td><td>mAP</td><td>คะแนนรวมของโมเดล</td></tr></table>""")

# ===== PART 2 =====
cover_slide("PART 2", "ลงมือทำแบบ Vibe Coding", "สั่ง Gemini ใน Google Colab ให้เขียนโค้ด Ultralytics YOLO26",
            "#b5e0a8", ["2.1 Vibe Coding คืออะไร", "2.2 เริ่มต้นใช้ Google Colab + Gemini", "2.3 Lab 1 – 10 : ใช้โมเดลสำเร็จรูป",
                        "2.4 Workshop : ฝึกโมเดลตรวจจับวัตถุของเราเอง", "2.5 ใช้งานจริงแบบ realtime ด้วย YOLO-Detector"])

section("PART 2 · ปฏิบัติ", "#d6efce")
slide("2.1 Vibe Coding คืออะไร", cols(ul(
    "<b>Vibe Coding</b> คือการเขียนโปรแกรมโดย <b>บอกสิ่งที่ต้องการเป็นภาษาพูด</b> ให้ AI เขียนโค้ดให้",
    "เราทำหน้าที่เป็น <b>“ผู้กำกับ”</b>: บอกเป้าหมาย ตรวจผลลัพธ์ และบอกให้แก้",
    "ไม่ต้องจำคำสั่ง แต่ต้อง <b>เข้าใจหลักการ</b> (จาก Part 1) เพื่อสั่งได้ถูก และรู้ว่าผลถูกหรือผิด",
), """<div class="cyc">
<div class="cy">① บอกสิ่งที่ต้องการ<br><small>(Prompt)</small></div>
<div class="cy">② AI เขียนโค้ด</div>
<div class="cy">③ กดรัน ▶</div>
<div class="cy">④ ดูผลลัพธ์</div>
<div class="cy">⑤ บอกให้แก้/เพิ่ม<br><small>วนกลับไปข้อ ②</small></div></div>""", ratio=[1.2, 1]))

slide("หลักการเขียน Prompt ให้ได้โค้ดที่ใช้งานได้", cols(ul(
    "<b>บอกเครื่องมือ</b>: “ใช้ไลบรารี ultralytics และโมเดล yolo26n.pt”",
    "<b>บอก input</b>: ภาพมาจากไหน (ลิงก์ / อัปโหลด / Google Drive)",
    "<b>บอก output</b>: อยากเห็นอะไร (แสดงภาพ / นับจำนวน / บันทึกไฟล์)",
    "<b>สั่งทีละขั้น</b>: งานใหญ่แบ่งเป็นหลาย prompt",
    "<b>รันไม่ผ่าน?</b> คัดลอก error ทั้งหมดส่งให้ Gemini แล้วบอกว่า “แก้ให้หน่อย”",
), '<div class="card red"><h3>✗ Prompt ไม่ดี</h3><p>“ทำ AI ตรวจจับคนให้หน่อย”</p></div>'
   '<div class="card green"><h3>✓ Prompt ที่ดี</h3><p>“เขียนโค้ด Python ใช้ไลบรารี ultralytics โหลดโมเดล yolo26n.pt '
   'ตรวจจับเฉพาะคนในภาพ https://ultralytics.com/images/bus.jpg แล้วแสดงภาพผลลัพธ์ และพิมพ์จำนวนคนที่เจอ”</p></div>', ratio=[1.2, 1]))

slide("ข้อควรระวังในการใช้ AI เขียนโค้ด", ul(
    "<b>AI ผิดได้</b>: ใช้ชื่อโมเดลผิด (เช่น yolov8n.pt) หรือคำสั่งเก่า ให้ตรวจว่าโค้ดใช้ <code>yolo26n.pt</code> ตามที่สั่ง",
    "<b>อ่านโค้ดคร่าว ๆ ก่อนรัน</b>: ดูว่าทำสิ่งที่เราสั่งจริง ไม่ลบไฟล์ใน Drive",
    "<b>ทุกคนได้โค้ดไม่เหมือนกัน</b>: เป็นเรื่องปกติ ถ้าผลลัพธ์ถูกก็ใช้ได้",
    "<b>อย่าใส่ข้อมูลส่วนตัว</b> รหัสผ่าน หรือ API key ลงใน prompt",
    "<b>ถ้าวนแก้ 3 ครั้งแล้วยังไม่ผ่าน</b> ให้ใช้โค้ดตัวอย่างในเอกสาร หรือถามพี่ ๆ",
) + tip("ทุก Lab ในเอกสารนี้มี <b>Prompt</b> + <b>โค้ดตัวอย่างที่ทดสอบแล้ว</b> ให้เทียบ", "ok"))

slide("2.2 Google Colab คืออะไร", cols(ul(
    "<b>Google Colaboratory (Colab)</b> คือบริการเขียนและรัน Python ผ่านเว็บเบราว์เซอร์ <b>ฟรี</b>",
    "ไม่ต้องติดตั้งอะไรในเครื่อง ใช้ได้ทุกคอมพิวเตอร์",
    "ยืม <b>การ์ดจอ (GPU) ของ Google</b> มาฝึกโมเดลได้ฟรี เร็วกว่า CPU หลายสิบเท่า",
    "ไฟล์งานเรียกว่า <b>Notebook (.ipynb)</b> แบ่งเป็นช่อง ๆ เรียกว่า <b>เซลล์ (cell)</b> กดรันทีละเซลล์ได้",
    "มี <b>Gemini</b> (AI ของ Google) ช่วยเขียนโค้ดในตัว",
), tip("ไฟล์ที่อยู่ในเครื่อง Colab จะ <b>หายเมื่อปิด</b> ต้องเก็บงานสำคัญไว้ใน Google Drive", "warn"), ratio=[1.5, 1]))

slide("สร้าง Notebook ใหม่", cols(ol(
    "เปิด <b>colab.research.google.com</b> และเข้าสู่ระบบด้วย Gmail",
    "กด <b>+ สมุดบันทึกใหม่</b> (ภาษาอังกฤษ: <b>New notebook</b>)",
    "ดับเบิลคลิกชื่อไฟล์มุมบนซ้าย เปลี่ยนเป็น <b>yolo26_lab.ipynb</b>",
    "Notebook (สมุดบันทึก) จะถูกบันทึกไว้ในโฟลเดอร์ <b>Colab Notebooks</b> ใน Google Drive อัตโนมัติ",
), img("img/colab_home.png", h=420, cap="กด + สมุดบันทึกใหม่ (New notebook)"), ratio=[1, 1.2]))

slide("เลือกใช้ GPU (T4)", cols(
    img("img/shots/colab_menu_gpu.png", h=380, cap="① เมนู Runtime → Change runtime type"),
    img("img/shots/colab_runtime_type.png", h=380, cap="② เลือก T4 GPU ③ กด Save"), ratio=[1.25, 1]) + tip(
    "บัญชีฟรีจะเห็นตัวเลือกน้อยกว่าในภาพ (ภาพนี้มาจากบัญชี Colab Pro) ให้เลือก <b>T4 GPU</b> "
    "และใช้ GPU ตอน <b>ฝึกโมเดล</b> เท่านั้น Lab 1–10 ใช้ CPU ก็พอ เพื่อประหยัดโควตา GPU ฟรี", "tip"))

slide("เรียกใช้ Gemini ใน Colab", img("img/shots/colab_gemini_ui.png", h=400) + ul(
    "① ในเซลล์ว่างกด <b>generate</b> (generate with AI) ให้ AI เขียนโค้ดลงเซลล์นั้น &nbsp; ② <b>ดินสอวิเศษ</b> ให้ AI แก้โค้ดในเซลล์",
    "③ ปุ่ม <b>✦</b> ด้านล่างเปิด/ปิดแผง Gemini &nbsp; ④ พิมพ์ prompt ในช่อง <b>What can I help you build?</b> "
    "(หน้าจอภาษาไทย: “ให้ฉันช่วยสร้างอะไรดี”) แล้วกด Enter พิมพ์ <b>ภาษาไทยได้</b>",
    "รันเซลล์: กด ▶ หรือ <b>Shift + Enter</b>"))

slide("ลองจริง : Gemini ตอบผิดได้!", img("img/shots/colab_gemini_wrong.png", h=420) + ul(
    "สั่งให้ใช้ <b>yolo26n.pt</b> แต่ Gemini เขียน <b>yolov8n.pt</b> ① (เกิดขึ้นจริงตอนทำเอกสารนี้)",
    "ก่อนกด ② <b>Accept &amp; Run</b> / Accept / Cancel ให้ <b>อ่านโค้ดก่อนเสมอ</b> ถ้าผิดให้พิมพ์บอก เช่น "
    "“โค้ดใช้ yolov8n.pt แต่ฉันสั่ง yolo26n.pt ช่วยแก้ให้ใช้ yolo26n.pt”"))

slide("ลองจริง : แก้แล้วกด Accept &amp; Run", img("img/shots/colab_run_result.png", h=440) + ul(
    "Gemini แก้เป็น <code>yolo26n.pt</code> และ <code>pip install -U ultralytics</code> แล้วรันให้ทันที",
    "ข้อความใต้เซลล์ยืนยันว่า <b>ดาวน์โหลด yolo26n.pt</b> และเจอ <b>4 persons, 1 bus</b> (กรอบแดง) ตรงกับ Lab 2"))

slide("Lab 1 : ติดตั้งไลบรารี Ultralytics", cols(prompt(
    "ติดตั้งไลบรารี ultralytics เวอร์ชันล่าสุด แล้วตรวจสอบว่าติดตั้งสำเร็จ แสดงเวอร์ชันและบอกว่าใช้ GPU ได้ไหม")
    + '<div class="lbl">โค้ดตัวอย่าง</div>' + code("""!pip install -U ultralytics

import ultralytics
ultralytics.checks()   # แสดงเวอร์ชัน Python, torch, GPU"""),
    '<div class="lbl">อธิบาย</div>' + ul(
        "<code>!</code> หน้าคำสั่ง = สั่งงานระบบ (เหมือนพิมพ์ใน Command Prompt)",
        "<code>pip install</code> = ติดตั้งไลบรารี ใช้เวลาประมาณ 30 วินาที",
        "ต้องได้ ultralytics <b>8.4 ขึ้นไป</b> จึงใช้ YOLO26 ได้",
        "ติดตั้งครั้งเดียวต่อ 1 session (ถ้า Colab ตัดการเชื่อมต่อ ต้องรันใหม่)"), ratio=[1.2, 1]))

lab(2, "ตรวจจับวัตถุในภาพตัวอย่าง",
    "ใช้ ultralytics โหลดโมเดล yolo26n.pt แล้วตรวจจับวัตถุในภาพ https://ultralytics.com/images/bus.jpg จากนั้นแสดงภาพผลลัพธ์ที่มีกรอบ",
    """from ultralytics import YOLO

# โหลดโมเดล (ครั้งแรกจะดาวน์โหลดอัตโนมัติ)
model = YOLO("yolo26n.pt")
url = "https://ultralytics.com/images/bus.jpg"
results = model(url)
results[0].show()   # แสดงภาพพร้อมกรอบ""",
    ul("โหลดโมเดลครั้งแรกจะดาวน์โหลดไฟล์ขนาดประมาณ 5 MB", "<code>results</code> เป็นรายการผลลัพธ์ (1 ภาพ = 1 ผลลัพธ์) จึงใช้ <code>[0]</code>",
       "ใต้เซลล์จะพิมพ์สรุป เช่น <i>4 persons, 1 bus</i>"), "img/fig/res_detect_bus.jpg", rh=260)

lab(3, "อัปโหลดภาพของตัวเอง",
    "เขียนโค้ดให้ฉันอัปโหลดรูปจากเครื่องคอมพิวเตอร์ แล้วใช้โมเดล yolo26n.pt ของ ultralytics ตรวจจับวัตถุในทุกรูปที่อัปโหลด และแสดงผล",
    """from google.colab import files
from ultralytics import YOLO

uploaded = files.upload()   # กด Choose Files
model = YOLO("yolo26n.pt")
for name in uploaded:
    results = model(name)
    results[0].show()""",
    ul("<code>files.upload()</code> ใช้ได้เฉพาะใน Colab", "อัปโหลดได้หลายรูปพร้อมกัน",
       "ลองถ่ายรูปห้องเรียน เพื่อน หรือของบนโต๊ะ แล้วดูว่าโมเดลรู้จักอะไรบ้าง") + tip("โมเดลพื้นฐานรู้จัก 80 ชนิด (ดูรายการหน้าถัดไป) ของที่ไม่อยู่ในรายการจะไม่ถูกตรวจจับ", "note"))

slide("80 วัตถุที่โมเดลพื้นฐาน (COCO) รู้จัก", '<div class="coco">' + "".join(
    f"<span><b>{i}</b> {n}</span>" for i, n in enumerate(
        "person bicycle car motorcycle airplane bus train truck boat traffic_light fire_hydrant stop_sign parking_meter bench bird cat dog horse sheep cow elephant bear zebra giraffe backpack umbrella handbag tie suitcase frisbee skis snowboard sports_ball kite baseball_bat baseball_glove skateboard surfboard tennis_racket bottle wine_glass cup fork knife spoon bowl banana apple sandwich orange broccoli carrot hot_dog pizza donut cake chair couch potted_plant bed toilet tv laptop mouse remote keyboard cell_phone microwave oven toaster sink refrigerator book clock vase scissors teddy_bear hair_drier toothbrush".split()))
      + "</div>" + tip("ตัวเลขหน้าชื่อคือ <b>class id</b> ใช้เลือกวัตถุใน Lab 5 เช่น 0 = person, 67 = cell phone", "tip"))

lab(4, "นับจำนวนวัตถุแต่ละชนิด",
    "ต่อจากโค้ดก่อนหน้า ให้นับว่าในภาพเจอวัตถุแต่ละชนิดกี่ชิ้น แล้วพิมพ์ออกมาเป็นภาษาไทย เช่น 'เจอ person 4 ชิ้น'",
    """from collections import Counter

r = results[0]
counts = Counter(
    r.names[int(c)] for c in r.boxes.cls)
for name, n in counts.items():
    print(f"เจอ {name} {n} ชิ้น")
print("รวมทั้งหมด", len(r.boxes), "ชิ้น")""",
    ul("<code>r.boxes.cls</code> = เลข class ของทุกกรอบ", "<code>r.names</code> = ตารางแปลงเลขเป็นชื่อ",
       "<code>Counter</code> = นับว่าแต่ละชื่อเจอกี่ครั้ง") + code("เจอ bus 1 ชิ้น\nเจอ person 4 ชิ้น\nรวมทั้งหมด 5 ชิ้น", 17))

lab(5, "เลือกเฉพาะวัตถุที่สนใจ + ปรับ confidence",
    "ตรวจจับเฉพาะคน (class 0) ในภาพ bus.jpg โดยแสดงเฉพาะกรอบที่ความมั่นใจมากกว่า 0.5 แล้วแสดงภาพผลลัพธ์",
    """url = "https://ultralytics.com/images/bus.jpg"
# classes=[0] คือคน (ใส่หลายค่าได้ เช่น [0, 5])
results = model.predict(url, classes=[0],
                        conf=0.5)
results[0].show()""",
    ul("<code>classes=[...]</code> เลือกเฉพาะ class id ที่ต้องการ", "<code>conf=</code> ตั้งเกณฑ์ความมั่นใจ (Part 1)",
       "ลองเปลี่ยน conf เป็น 0.1 และ 0.9 แล้วเทียบผล"), "img/fig/res_person_only.jpg", rh=250)

lab(6, "ดูพิกัดของกรอบ",
    "พิมพ์ข้อมูลของทุกกรอบที่เจอ ได้แก่ ชื่อวัตถุ ความมั่นใจ (เป็น %) และพิกัด x1 y1 x2 y2 รวมถึงความกว้างและความสูงของกรอบ",
    """r = results[0]
for box in r.boxes:
    x1, y1, x2, y2 = box.xyxy[0].int().tolist()
    name = r.names[int(box.cls)]
    conf = float(box.conf) * 100
    print(name, f"{conf:.0f}%", (x1, y1), (x2, y2))
    print("   กว้าง", x2 - x1, "สูง", y2 - y1)""",
    ul("<code>xyxy</code> = มุมบนซ้ายและมุมล่างขวา (Part 1 พิกัดในภาพ)", "มีแบบอื่นด้วย: <code>xywh</code> (จุดกลาง + กว้าง สูง), <code>xywhn</code> (สัดส่วน 0–1)")
    + code("person 87% (48, 397) (240, 902)\n   กว้าง 192 สูง 505\nperson 86% (222, 404) (345, 861)\n   กว้าง 123 สูง 457", 17)
    + tip("ไอเดีย: ใช้ตำแหน่งกรอบตรวจว่าคนเดินเข้าเขตห้ามเข้าหรือไม่", "tip"), code_size=16)

lab(7, "Segmentation : ระบายพื้นที่วัตถุ",
    "ใช้โมเดล yolo26n-seg.pt ของ ultralytics แบ่งส่วนวัตถุ (segmentation) ในภาพ bus.jpg แสดงผลลัพธ์ และบอกพื้นที่ของแต่ละวัตถุเป็นจำนวนพิกเซล",
    """model = YOLO("yolo26n-seg.pt")
url = "https://ultralytics.com/images/bus.jpg"
r = model(url)[0]
r.show()
for mask, c in zip(r.masks.data, r.boxes.cls):
    area = int(mask.sum())   # นับพิกเซลของวัตถุ
    print(r.names[int(c)], area, "พิกเซล")""",
    ul("เปลี่ยนชื่อโมเดลเป็น <b>-seg</b> ก็ได้งาน segmentation", "<code>masks</code> = ภาพขาวดำที่บอกว่าพิกเซลไหนเป็นวัตถุ",
       "พื้นที่ที่นับคิดบนภาพที่ย่อแล้ว (640) ไม่ใช่ขนาดจริง"), "img/fig/res_seg_bus.jpg", rh=240)

lab(8, "Pose : ตรวจท่าทาง",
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
        print(f"คนที่ {i+1}: ไม่ได้ยกมือขวา")""",
    ul("ได้จุด 17 จุดต่อคน เรียงตามลำดับ: 0 จมูก, 5–6 ไหล่, 7–8 ศอก, 9–10 ข้อมือ, 11–12 สะโพก ...",
       "ใช้หลักพิกัดจาก Part 1: <b>y น้อยกว่า = อยู่สูงกว่า</b>"), "img/fig/res_pose_zidane.jpg", rh=190, code_size=15)

lab(9, "Classification : ภาพนี้คืออะไร",
    "ใช้โมเดล yolo26n-cls.pt จำแนกภาพ bus.jpg แล้วพิมพ์ 5 อันดับแรกที่โมเดลคิดว่าเป็น พร้อมความมั่นใจเป็นเปอร์เซ็นต์",
    """model = YOLO("yolo26n-cls.pt")
url = "https://ultralytics.com/images/bus.jpg"
r = model(url)[0]
for i in r.probs.top5:
    p = float(r.probs.data[i]) * 100
    print(r.names[i], f"{p:.1f}%")""",
    ul("Classification ไม่ให้กรอบ ให้คำตอบเดียวทั้งภาพ", "โมเดลพื้นฐานรู้จัก 1,000 ชนิด",
       "<code>top5</code> = 5 คำตอบที่มั่นใจที่สุด") + code("minibus 51.6%\npolice_van 36.9%\ntrolleybus 9.6%\n...", 16),
    "img/fig/res_cls_bus.jpg", rh=180)

lab(10, "ตรวจจับในวิดีโอ",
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
    ul("<code>stream=True</code> ประมวลผลทีละเฟรม ไม่กินหน่วยความจำ", "<code>save=True</code> บันทึกวิดีโอที่มีกรอบ",
       "ใช้คลิปสั้น 10–20 วินาทีพอ (ถ้าเปิด GPU จะเร็วขึ้นมาก)",
       "ไฟล์ .avi เปิดด้วย VLC หรือ Windows Media Player ได้"), code_size=16)

slide("ภารกิจท้าทาย : ลองเขียน Prompt เอง", ol(
    "นับจำนวน <b>รถทุกชนิด</b> (car, bus, truck, motorcycle) ในภาพถนนที่ถ่ายเอง แล้วสรุปเป็นตาราง",
    "วาดกรอบเองด้วย OpenCV เป็น <b>สีเขียว</b> เฉพาะวัตถุที่มั่นใจมากกว่า 80% และ <b>สีแดง</b> ถ้าน้อยกว่า",
    "ตัด (crop) เฉพาะภาพคนแต่ละคนออกมา แล้วบันทึกเป็นไฟล์แยก",
    "ทำภาพ <b>เบลอหน้า/เบลอคน</b> อัตโนมัติ เพื่อปกป้องความเป็นส่วนตัว",
    "ใช้ segmentation เปลี่ยน <b>ฉากหลังเป็นสีเขียว</b> (green screen) เหลือแต่คน",
    "ใช้ pose นับว่าในภาพมีกี่คนที่ <b>ยกมือทั้งสองข้าง</b>",
) + tip("เคล็ดลับ: ถ้าโค้ดยาว ให้สั่งทีละขั้น เช่น “ขั้นแรกตรวจจับคนก่อน” → “ต่อไปตัดภาพคนออกมา” → “บันทึกเป็นไฟล์”", "tip"))

# ===== WORKSHOP =====
cover_slide("WORKSHOP", "ฝึกโมเดลตรวจจับวัตถุของเราเอง", "Object Detection : มือถือ → Roboflow → Colab → YOLO-Detector",
            "#9fd3c7", ["ขั้นที่ 1 วางแผนและถ่ายภาพ", "ขั้นที่ 2 ติด label บน Roboflow", "ขั้นที่ 3 ฝึกโมเดลบน Colab ด้วย Gemini",
                        "ขั้นที่ 4 ทดสอบและดาวน์โหลด best.pt", "ขั้นที่ 5 ใช้งานแบบ realtime ด้วย YOLO-Detector"])
section("WORKSHOP · Object Detection", "#cfeae4")

slide("ภาพรวม Workshop", """<div class="flow wf">
<div class="fbox">📱<br>ถ่ายภาพ<br><small>มือถือ 30–50 ภาพ/ชนิด</small></div><div class="farr">➜</div>
<div class="fbox c1">🏷️<br>ติด label<br><small>Roboflow</small></div><div class="farr">➜</div>
<div class="fbox c2">📦<br>Export zip<br><small>YOLO format</small></div><div class="farr">➜</div>
<div class="fbox c3">🧠<br>ฝึกโมเดล<br><small>Colab + Gemini</small></div><div class="farr">➜</div>
<div class="fbox c4">🎥<br>ใช้งานจริง<br><small>YOLO-Detector</small></div></div>""" + ul(
    "เป้าหมาย: ได้ไฟล์ <b>best.pt</b> ที่รู้จักวัตถุ 2–3 ชนิดของกลุ่มเรา และตรวจจับผ่านกล้องได้แบบ realtime",
    "ทำเป็น <b>กลุ่ม 2–3 คน</b>: คนหนึ่งถ่ายภาพ อีกคนเตรียม Roboflow / Colab",
    "เวลาที่ใช้ประมาณ 2 ชั่วโมงครึ่ง"))

slide("ขั้นที่ 1 วางแผน : เลือกวัตถุ", cols(ul(
    "เลือกวัตถุ <b>2–3 ชนิด</b> ที่ <b>ดูต่างกันชัดเจน</b> เช่น ปากกา / ยางลบ / กรรไกร",
    "ตั้งชื่อ class เป็น <b>ภาษาอังกฤษตัวเล็ก ไม่มีเว้นวรรค</b> เช่น <code>pen</code>, <code>eraser</code>, <code>scissors</code>",
    "ถ้าเลือกของที่โมเดลพื้นฐานรู้จักแล้ว (เช่น cell phone) ก็ได้ แต่จะไม่ท้าทาย",
    "เลี่ยงวัตถุที่ <b>เล็กมาก</b> หรือ <b>โปร่งใส</b> (ตรวจจับยาก)",
), tip("ห้ามถ่ายหน้าคนอื่นโดยไม่ได้ขออนุญาต และ <b>แผนฟรีของ Roboflow สร้างได้เฉพาะโปรเจกต์ Public</b> "
          "(คนอื่นค้นเจอได้) จึงห้ามใช้ภาพที่มีข้อมูลส่วนตัว", "warn"), ratio=[1.5, 1]))

slide("ขั้นที่ 1 ถ่ายภาพให้ได้ชุดข้อมูลที่ดี", cols(ul(
    "ถ่าย <b>30–50 ภาพต่อชนิด</b> (ยิ่งมากยิ่งดี)",
    "<b>เปลี่ยนมุม</b>: บน ข้าง เอียง กลับหัว",
    "<b>เปลี่ยนระยะ</b>: ใกล้ กลาง ไกล",
    "<b>เปลี่ยนฉากหลัง</b>: โต๊ะ มือถือไว้ กระดาษ พื้น",
    "<b>เปลี่ยนแสง</b>: ในห้อง ริมหน้าต่าง",
    "ถ่ายบางภาพให้มี <b>หลายวัตถุพร้อมกัน</b>",
    "ส่งรูปเข้าคอมพิวเตอร์ (LINE / Google Drive / สาย USB)",
), '<div class="card green"><h3>✓ ดี</h3><p>วัตถุชัด หลายมุม หลายฉากหลัง เหมือนตอนใช้งานจริง</p></div>'
   '<div class="card red"><h3>✗ ไม่ดี</h3><p>ถ่ายมุมเดิมรัว ๆ 50 ภาพ, ภาพเบลอ, วัตถุเล็กจนมองไม่เห็น</p></div>'
   + tip("ถ้าจะใช้กับเว็บแคมโน้ตบุ๊ก ลองถ่ายบางภาพที่ระยะประมาณ 50 ซม. เหมือนนั่งหน้าจอ", "tip"), ratio=[1.2, 1]))

slide("ขั้นที่ 2 Roboflow : สมัครและเข้าหน้าโปรเจกต์", cols(ol(
    "เปิด <b>roboflow.com</b> → <b>Get Started</b> → สมัครด้วย Google (Gmail)",
    "ตั้งชื่อ Workspace (อะไรก็ได้) แผนเลือก <b>Core Plan (Free Plan)</b> → <b>Continue</b>",
    "เมนูซ้ายกด <b>Projects</b> → <b>+ New Project</b>",
), img("img/roboflow_workspace.png", h=215, cap="สร้าง Workspace: Core Plan (Free Plan) → Continue")
   + img("img/roboflow_new_project.png", h=250, cap="① Projects → ② + New Project"), ratio=[1, 1.15]))

slide("ขั้นที่ 2 สร้างโปรเจกต์ Object Detection", img("img/shots/rf_newproject.png", h=430) + ol(
    "① <b>Project Name</b> เช่น <code>my-objects</code> &nbsp; ② Visibility เป็น <b>Public</b> (Private ต้องอัปเกรด) &nbsp; ③ เลือก <b>Object Detection</b> &nbsp; ④ กด <b>Create Public Project</b>"))

slide("ขั้นที่ 2 อัปโหลดภาพ", img("img/shots/rf_upload.png", h=440) + ol(
    "ลากไฟล์ภาพมาวาง หรือกด <b>Select Files</b> / <b>Select Folder</b> (ใช้ <b>Use Camera</b> ถ่ายจากเว็บแคมได้ด้วย)",
    "ภาพครบแล้วกด ② <b>Save and Continue</b>"))

slide("ขั้นที่ 2 เลือกวิธีติด label", cols(
    img("img/shots/rf_label_options.png", h=300, cap="เลือก <b>Label manually</b> (Auto Label ใช้ credit)"),
    img("img/shots/rf_start_annotating.png", h=300, cap="กด <b>Start Annotating</b>")) + ul(
    "<b>Auto Label</b> ให้ AI ช่วยติด label แต่ <b>ใช้ credit</b> (แผนฟรีมี 10 credit ต่อเดือน) ในคอร์สนี้ให้ติดเองเพื่อเข้าใจว่า label คืออะไร",
    "หรือคลิกที่ภาพใดก็ได้ในรายการ เพื่อเปิดหน้าติด label ของภาพนั้น"))

slide("ขั้นที่ 2 ติด label (Annotate)", cols(img("img/shots/rf_annotate.png", h=420), ol(
    "เลือก ① <b>Bounding Box Tool</b> (รูปสี่เหลี่ยม ในแถบเครื่องมือขวา)",
    "ลากกรอบ <b>พอดีขอบวัตถุ</b>",
    "② พิมพ์ชื่อ class (เช่น <code>pen</code>) ครั้งแรกกด ③ <b>Create class</b> ครั้งต่อไปเลือกจากรายการหรือกด Enter",
    "มีหลายวัตถุ ต้องตีกรอบ <b>ครบทุกชิ้น</b>",
), ratio=[1.45, 1]) + tip("ระวัง: ช่อง class จะเติมชื่อโปรเจกต์ไว้ให้ ต้องลบแล้วพิมพ์ชื่อ class เอง ถ้าพลาดแก้ชื่อทีหลังได้ที่ <b>Classes &amp; Tags</b>", "warn"))

slide("ขั้นที่ 2 เพิ่มภาพเข้า Dataset", cols(img("img/shots/rf_add_dataset.png", h=430), ul(
    "ติด label ภาพนี้เสร็จ กด ④ <b>Add to Dataset</b> ภาพจะเข้า dataset แล้วไปภาพถัดไปให้อัตโนมัติ",
    "ทำจนครบทุกภาพ",
    "ภาพที่ใช้ไม่ได้ (เบลอ ไม่มีวัตถุ) ข้ามได้",
), ratio=[1.45, 1]) + tip("label คือ “เฉลย” ถ้าเฉลยผิด โมเดลก็เรียนผิด แบ่งภาพกันทำในกลุ่มได้", "warn"))

slide("ขั้นที่ 2 สร้าง Version ของชุดข้อมูล", cols(img("img/shots/rf_version.png", h=430), ol(
    "เมนูซ้าย <b>Versions</b> → ① <b>Create New Version</b>",
    "<b>Train/Test Split</b>: กด Edit/Adjust Splits ให้มี <b>Valid ประมาณ 20%</b> (ถ้าเป็น Train 100% จะฝึกไม่ได้)",
    "② <b>Preprocessing</b>: Auto-Orient + Resize (ค่าเริ่มต้น 512×512 ใช้ได้ หรือแก้เป็น 640×640)",
    "<b>Augmentation</b>: ข้ามได้ (Ultralytics ทำให้ตอนฝึกอยู่แล้ว)",
    "กด <b>Create</b>",
), ratio=[1.35, 1]) + tip("การสร้าง Version <b>ใช้ credit</b> (Uses Credits) แผนฟรีมี 10 credit ต่อเดือน สร้างให้ครบในครั้งเดียว", "note"))

slide("ขั้นที่ 2 Export ชุดข้อมูลเป็น zip", cols(
    img("img/shots/rf_version_done.png", h=200, cap="Version ที่สร้างเสร็จ → ① Download Dataset")
    + img("img/shots/rf_download.png", h=330, cap="② Format <b>YOLO26</b> ③ Download zip to computer ④ Continue"),
    ol("ในหน้า Version กด ① <b>Download Dataset</b>",
       "② Format เลือก <b>YOLO26</b> (มีให้เลือกโดยตรง ถ้าไม่เห็นใช้ YOLOv8 / YOLOv11 ได้ รูปแบบเหมือนกัน)",
       "③ <b>Download zip to computer</b> → ④ <b>Continue</b>",
       "เปลี่ยนชื่อไฟล์เป็น <b>dataset.zip</b>")
    + code("""dataset.zip
 ├─ data.yaml    # ชื่อ class
 ├─ train/
 │   ├─ images/  # ภาพ
 │   └─ labels/  # label
 ├─ valid/
 └─ test/""", 17), ratio=[1.25, 1]))

slide("ขั้นที่ 3 อัปโหลด dataset.zip ขึ้น Google Drive", cols(
    img("img/old/p198.png", h=330, cap="① เปิด drive.google.com"),
    img("img/fig/drive_file_upload.png", h=330, cap="② New → <b>File upload</b> → เลือก dataset.zip")) + tip(
    "วางไฟล์ไว้ที่ <b>My Drive</b> ชั้นนอกสุด (ไม่ต้องสร้างโฟลเดอร์) ถ้าวางที่อื่นต้องบอก Gemini ให้ถูก", "note"))

slide("ขั้นที่ 3 เตรียม Colab สำหรับฝึก", cols(ol(
    "สร้าง Notebook ใหม่ ตั้งชื่อ <b>train_detect.ipynb</b>",
    "เปลี่ยน runtime เป็น <b>T4 GPU</b> (หน้า “เลือกใช้ GPU”)",
    "รันคำสั่งติดตั้ง <code>!pip install -U ultralytics</code> (Lab 1)",
    "จากนั้นทำตาม prompt หน้าถัดไปทีละเซลล์",
), tip("ระหว่างฝึก <b>ห้ามปิดแท็บ Colab</b> และอย่าปล่อยให้คอมพิวเตอร์พักหน้าจอนานเกินไป", "warn"), ratio=[1.3, 1]))

slide("ขั้นที่ 3 เชื่อม Google Drive และแตกไฟล์", cols(prompt(
    "เชื่อมต่อ Google Drive แล้วแตกไฟล์ /content/drive/MyDrive/dataset.zip ไปไว้ที่ /content/dataset จากนั้นแสดงเนื้อหาไฟล์ data.yaml และนับจำนวนภาพในโฟลเดอร์ train valid test")
    + '<div class="lbl">โค้ดตัวอย่าง</div>' + code("""from google.colab import drive
drive.mount("/content/drive")

%cd /content/drive/MyDrive
!unzip -q -o dataset.zip -d /content/dataset
!cat /content/dataset/data.yaml

import glob
for s in ["train", "valid", "test"]:
    p = f"/content/dataset/{s}/images/*"
    print(s, len(glob.glob(p)), "ภาพ")""", 16),
    img("img/old/p210.png", h=170, cap="กด Connect to Google Drive")
    + '<div class="row2">' + img("img/old/p211.png", h=200) + img("img/old/p212.png", h=200) + "</div>"
    + '<div class="cap">เลือกบัญชี Gmail → Continue (อาจต้องติ๊กอนุญาตทุกข้อ)</div>', ratio=[1.25, 1]))

slide("ขั้นที่ 3 สั่งฝึกโมเดล", cols(prompt(
    "ฝึกโมเดล YOLO26 สำหรับ object detection ด้วย ultralytics เริ่มจาก yolo26n.pt ใช้ข้อมูล /content/dataset/data.yaml "
    "จำนวน 100 epochs ขนาดภาพ 640 และบันทึกผลไว้ที่ Google Drive โฟลเดอร์ /content/drive/MyDrive/yolo_runs ชื่อ ws_detect "
    "(ถ้ามีโฟลเดอร์เดิมให้เขียนทับ)")
    + '<div class="lbl">โค้ดตัวอย่าง</div>' + code("""from ultralytics import YOLO

model = YOLO("yolo26n.pt")   # pretrained
model.train(
    data="/content/dataset/data.yaml",
    epochs=100,
    imgsz=640,
    batch=16,
    project="/content/drive/MyDrive/yolo_runs",
    name="ws_detect",
    exist_ok=True,   # ใช้โฟลเดอร์เดิม
)""", 16), ul(
    "<code>data</code> = ไฟล์ data.yaml จาก Roboflow",
    "<code>epochs</code> / <code>batch</code> / <code>imgsz</code> = Part 1",
    "<code>project</code> + <code>name</code> = ที่เก็บผล <b>บน Drive</b> (Colab ปิดแล้วไฟล์ไม่หาย)",
    "<code>exist_ok=True</code> ไม่อย่างนั้นการฝึกครั้งใหม่จะสร้าง ws_detect-2, -3 ...",
    "ใช้เวลาประมาณ <b>10–20 นาที</b> บน T4 (ขึ้นกับจำนวนภาพ)",
    "ระหว่างรอ ไปพักหรือช่วยเพื่อนกลุ่มอื่นได้"), ratio=[1.25, 1]))

slide("ขั้นที่ 3 อ่านข้อความระหว่างฝึก", code("""  Epoch   box_loss   cls_loss
 45/100      0.912      0.684
  Class   Images   Box(P      R   mAP50  mAP50-95)
    all       30   0.912  0.878   0.934     0.701""", 20) + ul(
    "<b>Epoch 45/100</b> = กำลังเรียนรอบที่ 45 จาก 100",
    "<b>box_loss</b> (ความผิดของกรอบ) และ <b>cls_loss</b> (ความผิดของชื่อ) ควร <b>ลดลง</b> เรื่อย ๆ",
    "<b>P, R</b> = Precision, Recall   <b>mAP50, mAP50-95</b> = คะแนนรวม (Part 1) ควร <b>เพิ่มขึ้น</b>",
    "จบแล้วจะมีข้อความ <code>Results saved to /content/drive/MyDrive/yolo_runs/ws_detect</code>",
) + tip("ตัวเลขในตัวอย่างเป็นเพียงตัวอย่าง ของแต่ละกลุ่มจะต่างกัน ถ้า mAP50 ต่ำกว่า 0.5 ให้ตรวจ label และเพิ่มภาพ", "note"))

slide("ขั้นที่ 3 ดูกราฟผลการฝึก", cols(prompt(
    "แสดงรูป results.png และ confusion_matrix.png จากโฟลเดอร์ /content/drive/MyDrive/yolo_runs/ws_detect ให้ดูหน่อย พร้อมอธิบายว่าโมเดลดีหรือไม่")
    + code("""from IPython.display import Image, display
d = "/content/drive/MyDrive/yolo_runs/ws_detect"
display(Image(f"{d}/results.png"))
display(Image(f"{d}/confusion_matrix.png"))""", 15), ul(
    "<b>results.png</b>: กราฟ loss (ควรลง) และ mAP (ควรขึ้น) ตามจำนวน epoch",
    "<b>confusion_matrix.png</b>: ตารางว่าโมเดลทายแต่ละ class ถูก/สับสนกับ class ไหน ช่องแนวทแยงยิ่งเข้มยิ่งดี",
    "<b>background</b> ในตาราง = กรณีมองไม่เห็นวัตถุ (FN) หรือทักผิดจากฉากหลัง (FP)",
    "ให้ Gemini ช่วยอธิบายกราฟได้"), ratio=[1.2, 1]))

lab("ทดสอบ", "ลองโมเดลกับภาพใหม่",
    "โหลดโมเดล best.pt จาก /content/drive/MyDrive/yolo_runs/ws_detect/weights แล้วให้ฉันอัปโหลดภาพใหม่ที่ไม่เคยใช้ฝึก ตรวจจับวัตถุ และแสดงผล",
    """from google.colab import files
from ultralytics import YOLO

d = "/content/drive/MyDrive/yolo_runs/ws_detect"
model = YOLO(f"{d}/weights/best.pt")
print(model.names)   # รายชื่อ class ของเรา
for name in files.upload():
    model(name, conf=0.5)[0].show()""",
    ul("<b>best.pt</b> = โมเดลรอบที่ได้ mAP สูงสุด", "<b>last.pt</b> = โมเดลรอบสุดท้าย (ใช้ฝึกต่อ)",
       "ทดสอบด้วยภาพ <b>ที่ไม่เคยใช้ฝึก</b> เท่านั้น จึงจะรู้ความสามารถจริง",
       "ถ้ายังทายผิดบ่อย: เพิ่มภาพที่คล้ายกรณีที่ผิด แล้วฝึกใหม่"))

slide("ขั้นที่ 4 ดาวน์โหลด best.pt", cols(
    '<div class="row2">' + img("img/old/p218.png", h=190, cap="① My Drive → yolo_runs → ws_detect") + img("img/old/p221.png", h=190, cap="② weights") + "</div>"
    + img("img/old/p222.png", h=230, cap="③ คลิกขวา best.pt → Download"),
    ul("หรือใช้โค้ด:") + code("""from google.colab import files
d = "/content/drive/MyDrive/yolo_runs/ws_detect"
files.download(f"{d}/weights/best.pt")""", 15)
    + ul("เก็บ <b>best.pt</b> ไว้ในโฟลเดอร์ที่หาง่าย เช่น Desktop",
         "ไฟล์มีขนาดประมาณ 5–6 MB",
         "เปลี่ยนชื่อได้ เช่น <code>pen_eraser.pt</code> (ต้องลงท้าย .pt)"), ratio=[1.2, 1]))

slide("ขั้นที่ 4 คืนเครื่อง GPU ให้ Google", cols(img("img/shots/colab_menu_disconnect.png", h=420,
    cap="เมนู Runtime → ① Disconnect and delete runtime → Yes"), ul(
    "ฝึกเสร็จและดาวน์โหลด best.pt แล้ว ให้ <b>ตัดการเชื่อมต่อ</b> ทุกครั้ง",
    "ประหยัดโควตา GPU ฟรีของบัญชีเราไว้ใช้ครั้งหน้า",
    "ไฟล์ที่บันทึกใน Google Drive <b>ไม่หาย</b>",
    "ไฟล์ใน /content (เช่น dataset ที่แตกไว้) <b>จะหาย</b>"), ratio=[1, 1.2]))

# ===== YOLO-Detector =====
section("WORKSHOP · ใช้งานจริง", "#cfeae4")
slide("ขั้นที่ 5 YOLO-Detector : ตรวจจับ realtime ไม่ต้องเขียนโค้ด", img("img/fig/gui_running.png", h=420) + ul(
    "โปรแกรม Windows สำเร็จรูป <b>ไม่ต้องติดตั้ง Python</b> แค่เลือกไฟล์โมเดล (.pt) แล้วกดเริ่ม",
    "ใช้ได้กับโมเดลทุกงาน: Detect, Segment, Classify, Pose, OBB (YOLO26 / YOLO11 / YOLOv8)",
    "ทำงานด้วย CPU แบบ offline: yolo26n ได้ประมาณ 15–45 FPS แล้วแต่เครื่อง"))

slide("ติดตั้ง YOLO-Detector", cols(ol(
    "รับไฟล์ <b>YOLO-Detector-v1.0-win64.zip</b> (ประมาณ 260 MB) จากผู้สอน",
    "คลิกขวาที่ไฟล์ zip → <b>Extract All…</b> → Extract",
    "เข้าไปในโฟลเดอร์ <b>YOLO-Detector</b> → ดับเบิลคลิก <b>YOLO-Detector.exe</b>",
    "เปิดครั้งแรกอาจใช้เวลา 10–20 วินาที",
), tip("ถ้า Windows แสดงหน้าต่างสีฟ้า <b>“Windows protected your PC”</b> ให้กด <b>More info</b> → <b>Run anyway</b> "
       "(เกิดเพราะโปรแกรมไม่ได้ซื้อใบรับรองจาก Microsoft)", "warn")
   + tip("<b>ห้ามย้ายไฟล์ .exe ออกจากโฟลเดอร์</b> เพราะต้องใช้ไฟล์ในโฟลเดอร์ _internal ด้วย ถ้าอยากได้ทางลัด ให้คลิกขวา → Send to → Desktop (create shortcut)", "note"), ratio=[1.1, 1]))

slide("วิธีใช้ YOLO-Detector", cols(img("img/fig/gui_running.png", h=330), ol(
    "<b>เลือกไฟล์โมเดล (.pt)</b> → เลือก best.pt ของกลุ่ม<br><small>โปรแกรมจะแสดงงาน (detect) และรายชื่อ class</small>",
    "<b>แหล่งภาพ</b>: กล้อง 0 = เว็บแคมในเครื่อง, กล้อง 1 = กล้อง USB หรือเลือกไฟล์วิดีโอ",
    "<b>confidence</b>: เลื่อนปรับเกณฑ์ความมั่นใจ (ปรับได้ระหว่างทำงาน)",
    "กด <b>▶ เริ่มตรวจจับ</b> / <b>■ หยุด</b>",
    "<b>บันทึกภาพ</b>: เก็บที่ Pictures\\YOLO-Detector",
    "ดู <b>FPS</b> และ <b>จำนวนวัตถุ</b> แต่ละชนิดด้านซ้าย",
), ratio=[1.25, 1]) + tip("โปรแกรมจำโมเดลและค่าที่ตั้งล่าสุดไว้ เปิดครั้งหน้าพร้อมใช้ทันที", "tip"))

slide("แก้ปัญหา YOLO-Detector", """<table class="tbl">
<tr><th>อาการ</th><th>วิธีแก้</th></tr>
<tr><td>เปิดกล้องไม่ได้ / ภาพดำ</td><td>ปิดโปรแกรมอื่นที่ใช้กล้อง (Zoom, Teams, LINE, Camera) แล้วลองเลือกกล้อง 1</td></tr>
<tr><td>โหลดโมเดลไม่สำเร็จ</td><td>ตรวจว่าเป็นไฟล์ .pt ที่ดาวน์โหลดครบ (ประมาณ 5 MB) ไม่ใช่ไฟล์ .zip หรือ .ipynb</td></tr>
<tr><td>ไม่เจอวัตถุเลย</td><td>ลด confidence ลง / เอาวัตถุเข้าใกล้กล้อง / แสงสว่างพอ</td></tr>
<tr><td>เจอผิดชนิดบ่อย</td><td>เพิ่มภาพฝึกที่ถ่ายด้วยเว็บแคม แล้วฝึกใหม่</td></tr>
<tr><td>ช้า (FPS ต่ำ)</td><td>ปิดโปรแกรมอื่น ใช้โมเดล n (nano) และเสียบสายชาร์จโน้ตบุ๊ก</td></tr>
<tr><td>ภาพกลับด้าน</td><td>ติ๊ก/เอาติ๊กออก “กลับด้านภาพ (กระจก)”</td></tr>
</table>""")

slide("นำเสนอผลงานกลุ่ม", ul(
    "โมเดลของกลุ่มรู้จักวัตถุอะไรบ้าง ใช้ภาพกี่ภาพ",
    "ได้ <b>mAP50</b> เท่าไร (จากข้อความตอนฝึก)",
    "สาธิตการตรวจจับผ่านเว็บแคมด้วย YOLO-Detector",
    "กรณีไหนที่โมเดลยังทายผิด และคิดว่าเป็นเพราะอะไร (ใช้คำศัพท์ Part 1: FP, FN, overfitting, ข้อมูลไม่หลากหลาย)",
    "ถ้ามีเวลาเพิ่ม จะปรับปรุงอย่างไร",
) + tip("ไอเดียต่อยอด: ตรวจนับสินค้าในตู้, แยกขยะรีไซเคิล, เตือนเมื่อไม่สวมหมวกกันน็อก, นับรถหน้าโรงเรียน", "tip"))

# ===== APPENDIX =====
cover_slide("ภาคผนวก", "Workshop เพิ่มเติม และข้อมูลอ้างอิง", "ทำต่อเองที่บ้านได้ ใช้ขั้นตอนเหมือน Workshop หลัก",
            "#d9d2ef", ["ก. Workshop Image Classification", "ข. Workshop Image Segmentation", "ค. Workshop Oriented Bounding Box",
                        "ง. รวม Prompt", "จ. ปัญหาที่พบบ่อยใน Colab"])
section("ภาคผนวก", "#e6e0f6")

slide("ก. Workshop Classification (1/2) : เตรียมข้อมูล", cols(ul(
    "งาน Classification บอก <b>ทั้งภาพ</b> ว่าเป็นอะไร ไม่ต้องตีกรอบ จึง <b>ติด label ง่ายที่สุด</b>",
    "ถ่ายภาพวัตถุให้เต็มภาพ ชนิดละ 30–50 ภาพ",
    "Roboflow: Create New Project → Project Type <b>Classification</b>",
    "อัปโหลดภาพ แล้วเลือก class ให้แต่ละภาพ (เลือกหลายภาพพร้อมกันได้)",
    "Generate Version → Download Dataset → Format <b>Folder Structure</b> → zip",
), code("""dataset_cls.zip
 ├─ train/
 │   ├─ pen/
 │   └─ eraser/
 ├─ valid/
 └─ test/""", 18), ratio=[1.3, 1]))

slide("ก. Workshop Classification (2/2) : ฝึกโมเดล", cols(prompt(
    "แตกไฟล์ /content/drive/MyDrive/dataset_cls.zip ไปที่ /content/dataset_cls แล้วฝึกโมเดล classification ด้วย yolo26n-cls.pt "
    "50 epochs ขนาดภาพ 224 บันทึกผลที่ /content/drive/MyDrive/yolo_runs ชื่อ ws_cls")
    + code("""%cd /content/drive/MyDrive
!unzip -q -o dataset_cls.zip -d /content/dataset_cls
from ultralytics import YOLO
model = YOLO("yolo26n-cls.pt")
model.train(
    data="/content/dataset_cls",
    epochs=50, imgsz=224,
    project="/content/drive/MyDrive/yolo_runs",
    name="ws_cls", exist_ok=True)""", 15), ul(
    "<code>data=</code> ชี้ไปที่ <b>โฟลเดอร์</b> (ไม่ใช่ data.yaml)",
    "ชื่อโฟลเดอร์ย่อย = ชื่อ class",
    "ผลวัดเป็น <b>top1 accuracy</b> (ทายถูกกี่ %)",
    "best.pt ใช้กับ YOLO-Detector ได้ทันที โปรแกรมจะแสดงชื่อ class และ % ที่มุมภาพ"), ratio=[1.3, 1]))

slide("ข. Workshop Segmentation", cols(ul(
    "Roboflow: Project Type <b>Instance Segmentation</b>",
    "ติด label ด้วย <b>Polygon Tool</b> คลิกรอบขอบวัตถุทีละจุด หรือใช้ <b>Smart Polygon</b> (AI ช่วยคลิกครั้งเดียว)",
    "Export Format <b>YOLOv8</b> (ไฟล์ label เป็นจุดรอบรูป)",
    "ใช้โมเดล <b>yolo26n-seg.pt</b>",
), prompt("แตกไฟล์ /content/drive/MyDrive/dataset_seg.zip ไปที่ /content/dataset_seg แล้วฝึกโมเดล segmentation ด้วย yolo26n-seg.pt 100 epochs ขนาดภาพ 640 บันทึกผลที่ /content/drive/MyDrive/yolo_runs ชื่อ ws_seg")
   + code("""model = YOLO("yolo26n-seg.pt")
model.train(
    data="/content/dataset_seg/data.yaml",
    epochs=100, imgsz=640,
    project="/content/drive/MyDrive/yolo_runs",
    name="ws_seg", exist_ok=True)""", 15), ratio=[1, 1.2])
      + tip("Segmentation ใช้เวลาติด label นานกว่า Detection 2–3 เท่า เริ่มจาก 20 ภาพต่อชนิดก่อน", "tip"))

slide("ค. Workshop Oriented Bounding Box (OBB)", cols(ul(
    "เหมาะกับวัตถุยาว ๆ ที่วางเอียง เช่น ปากกา ไม้บรรทัด หรือภาพมุมบน",
    "Roboflow: Project Type <b>Object Detection</b> แล้วติด label ด้วย <b>Polygon</b> 4 จุดตามมุมวัตถุ",
    "Export Format <b>YOLOv8 Oriented Bounding Boxes</b>",
    "ใช้โมเดล <b>yolo26n-obb.pt</b>",
    "ผลลัพธ์อยู่ใน <code>r.obb</code> แทน <code>r.boxes</code>",
), prompt("แตกไฟล์ /content/drive/MyDrive/dataset_obb.zip ไปที่ /content/dataset_obb แล้วฝึกโมเดล OBB ด้วย yolo26n-obb.pt 100 epochs ขนาดภาพ 640 บันทึกผลที่ /content/drive/MyDrive/yolo_runs ชื่อ ws_obb")
   + code("""model = YOLO("yolo26n-obb.pt")
model.train(
    data="/content/dataset_obb/data.yaml",
    epochs=100, imgsz=640,
    project="/content/drive/MyDrive/yolo_runs",
    name="ws_obb", exist_ok=True)""", 15), ratio=[1, 1.2]))

slide("ง. รวม Prompt ที่ใช้บ่อย", """<table class="tbl small">
<tr><th>อยากทำ</th><th>Prompt (ปรับชื่อไฟล์/ค่าได้)</th></tr>
<tr><td>ตรวจจับภาพ</td><td>ใช้ ultralytics โหลด yolo26n.pt ตรวจจับวัตถุในภาพ ___ แล้วแสดงผล</td></tr>
<tr><td>อัปโหลดภาพ</td><td>ให้ฉันอัปโหลดรูปจากเครื่อง แล้วตรวจจับด้วย yolo26n.pt และแสดงผลทุกรูป</td></tr>
<tr><td>นับวัตถุ</td><td>นับว่าเจอวัตถุแต่ละชนิดกี่ชิ้น พิมพ์เป็นภาษาไทย</td></tr>
<tr><td>กรองวัตถุ</td><td>แสดงเฉพาะ ___ (class ___) ที่ความมั่นใจมากกว่า ___</td></tr>
<tr><td>งานอื่น</td><td>ใช้โมเดล yolo26n-seg.pt / -pose.pt / -cls.pt / -obb.pt กับภาพ ___</td></tr>
<tr><td>วิดีโอ</td><td>อัปโหลดวิดีโอ ตรวจจับทุกเฟรมด้วย yolo26n.pt บันทึกผลแล้วดาวน์โหลด</td></tr>
<tr><td>เชื่อม Drive</td><td>เชื่อม Google Drive แล้วแตกไฟล์ ___.zip ไปที่ /content/___</td></tr>
<tr><td>ฝึกโมเดล</td><td>ฝึก YOLO26 ___ จาก yolo26n.pt ข้อมูล ___/data.yaml ___ epochs บันทึกที่ Drive</td></tr>
<tr><td>ดูผลฝึก</td><td>แสดง results.png และ confusion_matrix.png แล้วอธิบายว่าโมเดลดีไหม</td></tr>
<tr><td>แก้ error</td><td>โค้ดนี้ error ว่า (วาง error ทั้งหมด) แก้ให้หน่อย และอธิบายสาเหตุ</td></tr>
</table>""")

slide("จ. ปัญหาที่พบบ่อยใน Colab", """<table class="tbl small">
<tr><th>อาการ / ข้อความ</th><th>สาเหตุและวิธีแก้</th></tr>
<tr><td><code>ModuleNotFoundError: ultralytics</code></td><td>ยังไม่ได้ติดตั้ง หรือ Colab เพิ่งเริ่มใหม่ → รัน <code>!pip install -U ultralytics</code></td></tr>
<tr><td><code>FileNotFoundError</code> / <code>No such file</code></td><td>ชื่อไฟล์หรือที่อยู่ผิด → ดูไฟล์ที่แถบซ้าย (รูปโฟลเดอร์) คลิกขวา Copy path</td></tr>
<tr><td>โหลด yolo26n.pt ไม่ได้</td><td>ultralytics เวอร์ชันเก่า → ติดตั้งใหม่ด้วย <code>-U</code> แล้ว Runtime → Restart session</td></tr>
<tr><td>Cannot connect to GPU backend</td><td>โควตา GPU ฟรีหมด → รอวันถัดไป / ใช้บัญชีเพื่อน / ฝึกด้วย CPU โดยลด epochs</td></tr>
<tr><td><code>CUDA out of memory</code></td><td>หน่วยความจำการ์ดจอไม่พอ → ลด <code>batch</code> เป็น 8 หรือ 4</td></tr>
<tr><td>ฝึกอยู่แล้วหลุด</td><td>ผลที่ฝึกไปแล้วอยู่ใน Drive → ฝึกต่อด้วย <code>YOLO(".../weights/last.pt").train(resume=True)</code></td></tr>
<tr><td>Gemini ใช้ yolov8n.pt</td><td>บอก Gemini ให้เปลี่ยนเป็น yolo26n.pt หรือแก้ชื่อในโค้ดเอง</td></tr>
<tr><td>mAP ต่ำมาก</td><td>ตรวจ label ใน Roboflow, เพิ่มภาพ, เพิ่ม epochs</td></tr>
</table>""")

slide("รายการอ้างอิง", ul(
    "Ultralytics YOLO26 Documentation. https://docs.ultralytics.com/models/yolo26/",
    "Ultralytics Python Usage. https://docs.ultralytics.com/usage/python/",
    "Ultralytics Train / Predict Mode. https://docs.ultralytics.com/modes/",
    "Ultralytics YOLO Performance Metrics. https://docs.ultralytics.com/guides/yolo-performance-metrics/",
    "Redmon, J. et al. (2016). You Only Look Once: Unified, Real-Time Object Detection. CVPR.",
    "Roboflow Documentation. https://docs.roboflow.com/",
    "Google Colaboratory. https://colab.research.google.com/",
    "Lin, T.-Y. et al. (2014). Microsoft COCO: Common Objects in Context. ECCV.",
    "เอกสาร “การใช้ YOLO สำหรับการตรวจจับวัตถุในรูปภาพ” ฉบับปรับปรุงครั้งที่ 5",
    cls="refs"))

SLIDES.append(dict(title=None, style="none", cls="thanks", label="", color="", src=None,
                   body='<div class="ty-big">ขอบคุณครับ</div>'))

# ---------------------------------------------------------------- render
CSS = r"""
@font-face { font-family: 'Sarabun'; src: url('file:///C:/Windows/Fonts/THSarabunNew.ttf'); }
@font-face { font-family: 'Sarabun'; font-weight: bold; src: url('file:///C:/Windows/Fonts/THSarabunNew%20Bold.ttf'); }
@page { size: 1000px 750px; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: #888; }
body { font-family: 'Sarabun', 'Leelawadee UI', sans-serif; font-size: 32px; line-height: 1.22; color: #111;
       -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.slide { width: 1000px; height: 750px; position: relative; overflow: hidden; background: #fff;
         page-break-after: always; break-after: page; margin: 0 auto 12px; }
@media print { .slide { margin: 0; } body { background: #fff; } }
.hd { position: absolute; left: 40px; right: 40px; top: 30px; min-height: 66px; border-radius: 16px;
      padding: 10px 24px; font-weight: bold; font-size: 42px; display: flex; align-items: center; }
.hd.center { background: none !important; justify-content: center; font-size: 42px; top: 22px; font-family: 'Times New Roman', 'Sarabun', serif; }
.chip { position: absolute; right: 40px; top: 6px; font-size: 16px; color: #666; letter-spacing: .5px; }
.bd { position: absolute; left: 50px; right: 50px; top: 112px; bottom: 50px; font-size: 32px; }
.bd.center { top: 92px; }
.pn { position: absolute; right: 48px; bottom: 10px; font-size: 32px; font-weight: bold; font-family: 'Times New Roman', serif; }
.src { position: absolute; left: 14px; bottom: 8px; font-size: 12.5px; color: #333; font-family: 'Times New Roman', serif; max-width: 820px; }
ul, ol { margin: 4px 0 6px; padding-left: 30px; }
li { margin: 2px 0 5px; }
ul li::marker { color: #1d4e89; }
code { font-family: Consolas, monospace; font-size: .72em; background: #eef2f7; padding: 1px 5px; border-radius: 4px; color: #a3233a; }
pre.code { font-family: Consolas, monospace; font-size: .58em; line-height: 1.35; background: #f6f8fa; border: 1px solid #d0d7de;
           border-left: 5px solid #1d4e89; border-radius: 8px; padding: 9px 12px; margin: 6px 0; white-space: pre; color: #1f2328; overflow: hidden; }
pre.code .c { color: #57606a; font-family: 'Sarabun', Consolas; font-size: 1.3em; }
pre.code .s { color: #0a3069; }
.prompt { background: #f3edff; border: 2px solid #8b6fe8; border-radius: 12px; padding: 6px 14px 8px; margin: 2px 0 6px; font-size: .86em; line-height: 1.18; overflow-wrap: anywhere; }
.ptag { font-weight: bold; color: #5b3cc4; font-size: .8em; }
.lbl { font-weight: bold; color: #1d4e89; font-size: .72em; margin-top: 4px; }
.box { display: flex; gap: 10px; align-items: flex-start; border-radius: 10px; padding: 7px 14px; margin: 8px 0; font-size: .86em; line-height: 1.2; }
.box .ic { font-size: .9em; line-height: 1.3; }
.tip { background: #fff7d6; border: 1px solid #f0c94a; }
.warn { background: #ffe9e6; border: 1px solid #f19a8e; }
.note { background: #e8f2ff; border: 1px solid #94bdf0; }
.ok { background: #e6f6e6; border: 1px solid #8cc98c; }
.ph { border: 3px dashed #9aa5b1; border-radius: 12px; background: repeating-linear-gradient(45deg,#f7f8fa,#f7f8fa 12px,#eef0f3 12px,#eef0f3 24px);
      display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; color: #56606b; font-size: .8em; padding: 14px; margin: 6px 0; }
.ph div { font-size: 30px; }
figure { margin: 4px 0; text-align: center; }
figure img { max-width: 100%; display: inline-block; border-radius: 4px; }
.cap { font-size: .72em; color: #333; margin-top: 2px; text-align: center; }
.cols { display: flex; gap: 22px; align-items: flex-start; }
.cols > div { min-width: 0; }
.row2 { display: flex; gap: 8px; justify-content: center; }
.row2 figure { flex: 1; }
.tbl { border-collapse: collapse; width: 100%; font-size: .9em; margin: 6px 0; }
.tbl th { background: #1d4e89; color: #fff; padding: 4px 10px; text-align: left; }
.tbl td { border-bottom: 1px solid #ccd5e0; padding: 3px 10px; vertical-align: top; }
.tbl.small { font-size: .8em; }
.tbl.small td, .tbl.small th { padding: 2px 8px; }
.sched td:first-child { white-space: nowrap; font-weight: bold; }
.sched tr.p1 td { background: #fdeee4; } .sched tr.p2 td { background: #eaf6e6; }
.brk { text-align: center; color: #777; background: #f2f2f2; }
.card { border: 2px solid #94bdf0; background: #f3f8ff; border-radius: 14px; padding: 6px 16px; margin: 4px 0 10px; }
.card h3 { margin: 2px 0 4px; font-size: 1.05em; color: #1d4e89; }
.card p { margin: 4px 0; overflow-wrap: anywhere; }
.tbl td { overflow-wrap: anywhere; }
.card.green { border-color: #8cc98c; background: #f1faf0; } .card.green h3 { color: #2e7d32; }
.card.red { border-color: #f19a8e; background: #fff3f1; } .card.red h3 { color: #c62828; }
.grid5 { display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; text-align: center; font-size: .8em; }
.grid5 img { width: 100%; height: 250px; object-fit: cover; border-radius: 6px; display: block; margin-bottom: 4px; }
.grid3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; text-align: center; font-size: .82em; }
.grid3 img { width: 100%; height: 300px; object-fit: contain; display: block; margin-bottom: 4px; }
.timeline { display: flex; gap: 6px; margin: 60px 0 40px; }
.ty { flex: 1; text-align: center; font-weight: bold; font-size: .9em; padding: 22px 2px; border-radius: 10px; border: 2px solid #345;
      display: flex; flex-direction: column; gap: 10px; }
.ty span { font-size: .8em; font-weight: normal; background: #fff; border-radius: 6px; padding: 4px 2px; margin: 0 4px; }
.ty.now { border: 4px solid #2e7d32; transform: scale(1.08); }
.ty.now span { font-weight: bold; color: #2e7d32; }
.vs { display: flex; align-items: center; gap: 10px; }
.vsbox { flex: 1; text-align: center; font-weight: bold; font-size: .85em; }
.vsbox img { width: 100%; height: 250px; object-fit: cover; border-radius: 8px; }
.vsarrow { font-weight: bold; font-size: 30px; color: #c62828; }
.nums { font-family: Consolas, monospace; font-size: 12.5px; line-height: 1.55; background: #111; color: #4f4; padding: 8px 4px; border-radius: 8px; height: 250px; font-weight: normal; }
.calc { margin: 10px 0 16px; }
.crow { display: flex; justify-content: space-between; border-bottom: 2px dashed #bbb; padding: 10px 6px; font-size: 1em; }
.crow b { color: #1d4e89; }
.ans { margin-top: 18px; padding: 8px 14px; background: #f2f2f2; border-radius: 10px; font-size: .8em; color: #555; }
.flow { display: flex; align-items: stretch; justify-content: center; gap: 6px; margin: 16px 0 22px; }
.fbox { flex: 1; text-align: center; border: 2px solid #345; border-radius: 12px; padding: 12px 4px; font-weight: bold; font-size: .9em; background: #eef2f7; }
.fbox small { font-weight: normal; font-size: .8em; }
.fbox.c1 { background: #fde0d0; } .fbox.c2 { background: #fff1b8; } .fbox.c3 { background: #d6efce; } .fbox.c4 { background: #cfe3fb; }
.farr { align-self: center; font-size: 30px; color: #345; }
.wf .fbox { font-size: .85em; }
.loop { display: flex; align-items: center; gap: 6px; margin-top: 10px; }
.lbx { flex: 1; text-align: center; background: #eef2f7; border: 2px solid #1d4e89; border-radius: 12px; padding: 10px 4px; font-weight: bold; font-size: .85em; }
.lbx small { font-weight: normal; font-size: .8em; }
.larr { font-size: 28px; color: #1d4e89; }
.loopback { text-align: center; color: #1d4e89; font-weight: bold; font-size: .9em; margin: 6px 0 14px; }
.split { display: flex; height: 92px; border-radius: 12px; overflow: hidden; margin: 14px 0 16px; border: 2px solid #345; }
.split div { min-width: 120px; display: flex; flex-direction: column; justify-content: center; align-items: center; font-weight: bold; font-size: 1em; }
.split small { font-weight: normal; font-size: .75em; }
.formula { font-size: 1em; display: flex; align-items: center; gap: 10px; justify-content: center; margin: 12px 0; font-weight: bold; }
.frac { display: inline-flex; flex-direction: column; text-align: center; }
.frac span:first-child { border-bottom: 2px solid #111; padding: 0 6px; }
.cyc { display: grid; grid-template-columns: 1fr; gap: 8px; }
.cy { background: #f3edff; border: 2px solid #8b6fe8; border-radius: 12px; padding: 6px 12px; font-weight: bold; text-align: center; font-size: .85em; }
.cy small { font-weight: normal; font-size: .75em; }
.coco { display: grid; grid-template-columns: repeat(6, 1fr); gap: 2px 6px; font-size: .7em; line-height: 1.15; margin-bottom: 4px; }
.coco span b { color: #1d4e89; display: inline-block; min-width: 22px; }
.refs li { font-size: .82em; }
/* cover / section slides */
.title-slide .tbox1 { position: absolute; left: 100px; right: 100px; top: 58px; height: 220px; background: #f2a987; border-radius: 40px; text-align: center; padding-top: 30px; }
.t1 { font-size: 48px; font-weight: bold; font-family: 'Sarabun'; }
.t2 { font-size: 46px; font-weight: bold; color: #1414c8; font-family: 'Sarabun'; }
.t3 { font-size: 28px; color: #333; margin-top: 4px; }
.title-slide .tbox2 { position: absolute; left: 100px; right: 100px; top: 295px; height: 365px; background: #b7e0a3; border-radius: 40px;
                      text-align: center; padding-top: 26px; font-size: 30px; font-weight: bold; line-height: 1.32; }
.dl { color: #c00; margin-top: 4px; }
.link { font-size: 72px; color: #1414c8; font-family: 'Times New Roman', serif; display: flex; justify-content: center; align-items: center; gap: 70px; line-height: 1.1; }
.py { width: 88px; height: 88px; }
.ver { position: absolute; right: 22px; top: 8px; font-size: 19px; }
.sec .cover { position: absolute; left: 60px; right: 60px; top: 70px; height: 300px; border-radius: 40px; text-align: center; padding-top: 34px; }
.pnum { font-size: 34px; font-weight: bold; letter-spacing: 6px; color: #333; }
.ptitle { font-size: 60px; font-weight: bold; color: #10236b; line-height: 1.1; margin-top: 6px; }
.psub { font-size: 30px; color: #333; margin-top: 10px; }
.toc { position: absolute; left: 120px; right: 100px; top: 400px; font-size: 32px; font-weight: bold; list-style: none; padding: 0; }
.toc li { margin: 6px 0; padding-left: 36px; position: relative; }
.toc li::before { content: '▸'; position: absolute; left: 0; color: #10236b; }
.thanks .ty-big { position: absolute; top: 260px; width: 100%; text-align: center; font-size: 110px; font-weight: bold; color: #10236b; }
.thanks .ty-sub { position: absolute; top: 430px; width: 100%; text-align: center; font-size: 40px; }
.overflow { outline: 6px solid red; }
"""

CHECK_JS = r"""
<script>
function fits(bd, inner) {
  const B = bd.getBoundingClientRect();
  if (inner.getBoundingClientRect().bottom > B.bottom + 1) return false;
  for (const e of inner.querySelectorAll('.cols > div, figure, table, pre, .box, .grid3, .grid5'))
    { const r = e.getBoundingClientRect(); if (r.bottom > B.bottom + 1 || r.right > B.right + 2) return false;
      if (e.tagName === 'PRE' && e.scrollWidth > e.clientWidth + 1) return false; }
  return true;
}
window.addEventListener('load', () => {
  const zooms = [], bad = [];
  document.querySelectorAll('.slide').forEach((s, i) => {
    const bd = s.querySelector('.bd'); if (!bd) return;
    const inner = bd.querySelector('.inner');
    let z = 1.28;
    for (; z >= 0.70; z -= 0.02) { inner.style.zoom = z.toFixed(2); if (fits(bd, inner)) break; }
    zooms.push((i+1) + ':' + z.toFixed(2));
    if (!fits(bd, inner)) { bad.push(i+1); s.classList.add('overflow'); }
  });
  document.body.setAttribute('data-shrunk', zooms.filter(t => parseFloat(t.split(':')[1]) < 0.9).join(','));
  document.body.setAttribute('data-overflow', bad.join(','));
});
</script>"""


def render():
    parts = []
    for n, s in enumerate(SLIDES, 1):
        h = []
        if s["label"]:
            h.append(f'<div class="chip">{s["label"]}</div>')
        if s["title"]:
            style = s["style"]
            bg = "" if style == "center" else f' style="background:{s["color"]}"'
            h.append(f'<div class="hd {style}"{bg}>{s["title"]}</div>')
        if s["style"] == "none":
            h.append(s["body"])
        else:
            h.append(f'<div class="bd {s["style"]}"><div class="inner">{s["body"]}</div></div>')
        if s.get("src"):
            h.append(f'<div class="src">{s["src"]}</div>')
        if n > 1:
            h.append(f'<div class="pn">{n}</div>')
        parts.append(f'<section class="slide {s["cls"]}">' + "".join(h) + "</section>")
    doc = ('<!doctype html><html lang="th"><head><meta charset="utf-8"><title>YOLO26 Vibe Coding v6</title>'
           f"<style>{CSS}</style></head><body>" + "\n".join(parts) + CHECK_JS + "</body></html>")
    OUT_HTML.write_text(doc, encoding="utf-8")
    print("slides:", len(SLIDES))


def check_overflow():
    r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--allow-file-access-from-files",
                        "--virtual-time-budget=8000", "--window-size=1000,750", "--dump-dom", OUT_HTML.as_uri()],
                       capture_output=True, text=True, encoding="utf-8")
    for k in ("shrunk", "overflow"):
        m = re.search(rf'data-{k}="([^"]*)"', r.stdout)
        print(k + ":", m.group(1) if m else "?")


def to_pdf():
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--allow-file-access-from-files", "--no-pdf-header-footer",
                    "--virtual-time-budget=8000", f"--print-to-pdf={OUT_PDF}", OUT_HTML.as_uri()],
                   capture_output=True, check=True)
    print("pdf:", OUT_PDF, f"{OUT_PDF.stat().st_size/1e6:.1f} MB")


if __name__ == "__main__":
    render()
    check_overflow()
    to_pdf()
