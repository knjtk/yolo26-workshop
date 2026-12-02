"""Generate theory figures and YOLO26 result images for the v6 handout."""
import os
from pathlib import Path

import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle, FancyArrowPatch

ROOT = Path(r"D:/yolo26/v6")
SRC = ROOT / "img" / "src"
OUT = ROOT / "img" / "fig"
MODELS = Path(r"D:/yolo26/realtime_app/test_models")
OUT.mkdir(parents=True, exist_ok=True)

for f in ["THSarabunNew.ttf", "THSarabunNew Bold.ttf"]:
    for d in [Path(r"C:/Windows/Fonts"), Path.home() / "AppData/Local/Microsoft/Windows/Fonts"]:
        if (d / f).exists():
            font_manager.fontManager.addfont(str(d / f))
            break
plt.rcParams["font.family"] = "TH Sarabun New"
plt.rcParams["font.size"] = 22
plt.rcParams["axes.unicode_minus"] = False

BUS = cv2.imread(str(SRC / "bus.jpg"))
ZID = cv2.imread(str(SRC / "zidane.jpg"))
BOATS = cv2.imread(str(SRC / "boats.jpg"))


def rgb(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def save(fig, name):
    fig.savefig(OUT / name, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", name)


# 1. pixel zoom --------------------------------------------------------------
def fig_pixel_zoom():
    img = rgb(BUS)
    x0, y0, s = 132, 432, 12  # crop of the man face area
    crop = img[y0:y0 + s, x0:x0 + s]
    gray = cv2.cvtColor(crop, cv2.COLOR_RGB2GRAY)
    fig, axs = plt.subplots(1, 3, figsize=(15, 5.6), gridspec_kw={"width_ratios": [0.75, 1, 1]})
    axs[0].imshow(img); axs[0].add_patch(Rectangle((x0, y0), s, s, fill=False, ec="red", lw=3))
    axs[0].set_title("ภาพทั้งภาพ"); axs[0].axis("off")
    axs[1].imshow(crop, interpolation="nearest")
    axs[1].set_title(f"ขยายกรอบแดง ({s}×{s} พิกเซล)")
    axs[1].set_xticks(np.arange(-.5, s, 1)); axs[1].set_yticks(np.arange(-.5, s, 1))
    axs[1].grid(color="white", lw=1); axs[1].set_xticklabels([]); axs[1].set_yticklabels([])
    axs[1].tick_params(length=0)
    axs[2].imshow(gray, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
    for i in range(s):
        for j in range(s):
            v = gray[i, j]
            axs[2].text(j, i, str(v), ha="center", va="center", fontsize=11,
                        color="black" if v > 120 else "white")
    axs[2].set_title("คอมพิวเตอร์เห็นเป็น 'ตัวเลข'"); axs[2].axis("off")
    save(fig, "pixel_zoom.png")


# 2. RGB channels -------------------------------------------------------------
def fig_rgb():
    img = rgb(cv2.resize(ZID, (640, 360)))
    fig, axs = plt.subplots(2, 2, figsize=(12, 7.2))
    axs = axs.flatten()
    axs[0].imshow(img); axs[0].set_title("ภาพสี (RGB)")
    names = [("R (แดง)", 0, "Reds"), ("G (เขียว)", 1, "Greens"), ("B (น้ำเงิน)", 2, "Blues")]
    for ax, (t, c, cm) in zip(axs[1:], names):
        ax.imshow(img[:, :, c], cmap=cm, vmin=0, vmax=255); ax.set_title(t)
    for ax in axs: ax.axis("off")
    save(fig, "rgb_channels.png")


def fig_color_mix():
    fig, ax = plt.subplots(figsize=(11, 3.4))
    samples = [((255, 0, 0), "แดง"), ((0, 255, 0), "เขียว"), ((0, 0, 255), "น้ำเงิน"),
               ((255, 255, 0), "เหลือง"), ((255, 255, 255), "ขาว"), ((0, 0, 0), "ดำ"),
               ((255, 140, 0), "ส้ม")]
    for i, (c, n) in enumerate(samples):
        ax.add_patch(Rectangle((i * 1.5, 0), 1.2, 1.2, color=np.array(c) / 255, ec="#555"))
        ax.text(i * 1.5 + .6, -.25, n, ha="center", va="top", fontsize=24, weight="bold")
        ax.text(i * 1.5 + .6, -.75, f"({c[0]},{c[1]},{c[2]})", ha="center", va="top", fontsize=20)
    ax.set_xlim(-.2, len(samples) * 1.5); ax.set_ylim(-1.3, 1.3); ax.axis("off")
    save(fig, "color_mix.png")


# 3. grayscale ramp + gray image --------------------------------------------
def fig_gray():
    img = rgb(cv2.resize(ZID, (640, 360)))
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    fig = plt.figure(figsize=(14, 5.2))
    a1 = fig.add_axes([0, .3, .48, .7]); a1.imshow(img); a1.set_title("ภาพสี: 3 ค่า/พิกเซล"); a1.axis("off")
    a2 = fig.add_axes([.52, .3, .48, .7]); a2.imshow(gray, cmap="gray"); a2.set_title("ภาพขาวดำ (Grayscale): 1 ค่า/พิกเซล"); a2.axis("off")
    a3 = fig.add_axes([.1, .08, .8, .1]); a3.imshow(np.tile(np.arange(256), (10, 1)), cmap="gray", aspect="auto")
    a3.set_yticks([]); a3.set_xticks([0, 64, 128, 192, 255])
    a3.set_xlabel("0 = ดำสนิท   ไล่ไปจนถึง   255 = ขาวสุด")
    save(fig, "grayscale.png")


# 4. resolution ---------------------------------------------------------------
def fig_resolution():
    img = rgb(BUS)
    sizes = [(16, 21), (48, 64), (810, 1080)]
    fig, axs = plt.subplots(1, 3, figsize=(13, 6.2))
    for ax, (w, h) in zip(axs, sizes):
        small = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
        ax.imshow(small, interpolation="nearest"); ax.axis("off")
        ax.set_title(f"{w}×{h} = {w*h:,} พิกเซล", fontsize=24)
    save(fig, "resolution.png")


# 5. coordinates --------------------------------------------------------------
def fig_coords():
    img = rgb(BUS)
    h, w = img.shape[:2]
    x1, y1, x2, y2 = 50, 400, 245, 905
    fig, ax = plt.subplots(figsize=(7.5, 8.5))
    ax.imshow(img)
    ax.add_patch(Rectangle((x1, y1), x2 - x1, y2 - y1, fill=False, ec="lime", lw=4))
    ax.plot([x1], [y1], "o", color="yellow", ms=14, mec="black")
    ax.plot([x2], [y2], "o", color="yellow", ms=14, mec="black")
    ax.text(x1 + 10, y1 - 15, f"(x1, y1) = ({x1}, {y1})", color="white", fontsize=24, weight="bold",
            bbox=dict(fc="black", alpha=.7))
    ax.text(x2 - 190, y2 + 60, f"(x2, y2) = ({x2}, {y2})", color="white", fontsize=24, weight="bold",
            bbox=dict(fc="black", alpha=.7))
    ax.plot([0], [0], "o", color="red", ms=18, clip_on=False)
    ax.annotate("(0, 0) มุมบนซ้าย", (0, 0), (120, 90), color="red", fontsize=28, weight="bold",
                arrowprops=dict(arrowstyle="->", color="red", lw=3), bbox=dict(fc="white", alpha=.85))
    ax.annotate("", (w - 20, -40), (60, -40), arrowprops=dict(arrowstyle="->", lw=3), annotation_clip=False)
    ax.text(w / 2, -60, f"แกน x (กว้าง {w} พิกเซล)", ha="center", fontsize=26)
    ax.annotate("", (-40, h - 20), (-40, 60), arrowprops=dict(arrowstyle="->", lw=3), annotation_clip=False)
    ax.text(-75, h / 2, f"แกน y (สูง {h} พิกเซล)", rotation=90, va="center", fontsize=26)
    ax.set_xticks([]); ax.set_yticks([])
    save(fig, "coordinates.png")


# 6. convolution / filter ----------------------------------------------------
def fig_conv_grid():
    rng = np.array([[10, 10, 10, 200, 200, 200]] * 6)
    k = np.array([[-1, 0, 1], [-1, 0, 1], [-1, 0, 1]])
    fig, axs = plt.subplots(1, 3, figsize=(15, 5.4), gridspec_kw={"width_ratios": [1.15, .6, 1]})
    ax = axs[0]
    ax.imshow(rng, cmap="gray", vmin=0, vmax=255)
    for i in range(6):
        for j in range(6):
            ax.text(j, i, rng[i, j], ha="center", va="center", fontsize=20, color="red" if rng[i, j] > 100 else "white")
    ax.add_patch(Rectangle((0.5, 0.5), 3, 3, fill=False, ec="orange", lw=5))
    ax.set_title("ภาพ 6×6 (มีขอบตรงกลาง)"); ax.axis("off")
    ax = axs[1]
    ax.imshow(np.zeros((3, 3)), cmap="Oranges", vmin=0, vmax=1)
    for i in range(3):
        for j in range(3):
            ax.text(j, i, k[i, j], ha="center", va="center", fontsize=30, weight="bold")
    for t in np.arange(-.5, 3, 1):
        ax.axhline(t, color="orange", lw=2); ax.axvline(t, color="orange", lw=2)
    ax.set_title("Filter 3×3\n(ตัวหาขอบแนวตั้ง)"); ax.axis("off")
    out = np.zeros((4, 4), int)
    for i in range(4):
        for j in range(4):
            out[i, j] = int((rng[i:i + 3, j:j + 3] * k).sum())
    ax = axs[2]
    ax.imshow(np.abs(out), cmap="gray")
    for i in range(4):
        for j in range(4):
            ax.text(j, i, out[i, j], ha="center", va="center", fontsize=22, color="red" if out[i, j] else "white")
    ax.add_patch(Rectangle((-.5, -.5), 1, 1, fill=False, ec="orange", lw=5))
    ax.set_title("ผลลัพธ์: ค่าสูง = เจอขอบ"); ax.axis("off")
    save(fig, "conv_grid.png")


def fig_filters_real():
    img = cv2.resize(BUS, (405, 540))
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(img, (21, 21), 0)
    sx = cv2.convertScaleAbs(cv2.Sobel(gray, cv2.CV_16S, 1, 0, ksize=3))
    sy = cv2.convertScaleAbs(cv2.Sobel(gray, cv2.CV_16S, 0, 1, ksize=3))
    sharp = cv2.filter2D(img, -1, np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]]))
    panels = [(rgb(img), "ภาพต้นฉบับ", None), (rgb(blur), "Filter เบลอ", None), (rgb(sharp), "Filter เพิ่มความคม", None),
              (sx, "Filter หาขอบแนวตั้ง", "gray"), (sy, "Filter หาขอบแนวนอน", "gray")]
    fig, axs = plt.subplots(1, 5, figsize=(19, 5.4))
    for ax, (im, t, cm) in zip(axs, panels):
        ax.imshow(im, cmap=cm); ax.set_title(t, fontsize=24); ax.axis("off")
    save(fig, "filters_real.png")


# 7. real CNN feature maps from yolo26n --------------------------------------
def fig_feature_maps():
    import torch
    from ultralytics import YOLO
    model = YOLO(str(MODELS / "yolo26n.pt"))
    net = model.model.model
    img = cv2.resize(BUS, (480, 640))
    x = torch.from_numpy(rgb(img)).permute(2, 0, 1).float().unsqueeze(0) / 255.0
    feats = {}
    targets = {0: "ชั้นแรก ๆ: เห็นขอบ/เส้น", 2: "ชั้นกลาง: เห็นลวดลาย/รูปทรง", 6: "ชั้นลึก: เห็นส่วนของวัตถุ"}
    with torch.no_grad():
        y = x
        for i, m in enumerate(net[:7]):
            y = m(y)
            if i in targets:
                feats[i] = y[0]
    fig, axs = plt.subplots(3, 5, figsize=(16, 12.5))
    for r, (i, title) in enumerate(targets.items()):
        f = feats[i]
        act = f.flatten(1).std(1)
        idx = act.argsort(descending=True)[:4].tolist()
        axs[r, 0].imshow(rgb(img)); axs[r, 0].axis("off")
        axs[r, 0].set_title(title, fontsize=26, loc="left", x=0, weight="bold")
        for c, ch in enumerate(idx):
            m = f[ch].numpy()
            axs[r, c + 1].imshow(m, cmap="magma"); axs[r, c + 1].axis("off")
            axs[r, c + 1].set_title(f"{m.shape[1]}×{m.shape[0]}", fontsize=18)
    fig.tight_layout()
    save(fig, "feature_maps.png")


# 8. augmentation -------------------------------------------------------------
def fig_augment():
    img = rgb(cv2.resize(ZID, (480, 270)))
    flip = img[:, ::-1]
    bright = np.clip(img.astype(int) + 70, 0, 255).astype(np.uint8)
    dark = np.clip(img.astype(int) * .45, 0, 255).astype(np.uint8)
    M = cv2.getRotationMatrix2D((240, 135), 12, 1.15)
    rot = cv2.warpAffine(img, M, (480, 270), borderValue=(114, 114, 114))
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV); hsv[..., 0] = (hsv[..., 0].astype(int) + 40) % 180
    hue = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
    panels = [(img, "ต้นฉบับ"), (flip, "กลับซ้าย-ขวา"), (bright, "สว่างขึ้น"), (dark, "มืดลง"),
              (rot, "หมุน + ซูม"), (hue, "เปลี่ยนโทนสี")]
    fig, axs = plt.subplots(2, 3, figsize=(15, 6.2))
    for ax, (im, t) in zip(axs.flat, panels):
        ax.imshow(im); ax.set_title(t, fontsize=26); ax.axis("off")
    save(fig, "augment.png")


# 9. IoU -----------------------------------------------------------------------
def fig_iou():
    fig, axs = plt.subplots(1, 3, figsize=(15, 5.4))
    cases = [((1, 1, 4, 4), (3.2, 3.2, 4, 4)), ((1, 1, 4, 4), (2.3, 2.0, 4, 4)), ((1, 1, 4, 4), (1.3, 1.25, 4, 4))]
    for ax, (a, b) in zip(axs, cases):
        ax.add_patch(Rectangle(a[:2], a[2], a[3], fill=False, ec="green", lw=4))
        ax.add_patch(Rectangle(b[:2], b[2], b[3], fill=False, ec="red", lw=4, ls="--"))
        ix = max(0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
        iy = max(0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
        inter = ix * iy; union = a[2] * a[3] + b[2] * b[3] - inter
        ax.add_patch(Rectangle((max(a[0], b[0]), max(a[1], b[1])), ix, iy, color="gold", alpha=.6))
        iou = inter / union
        verdict = "แย่" if iou < .3 else ("พอใช้" if iou < .7 else "ดีมาก")
        ax.set_title(f"IoU = {iou:.2f}  ({verdict})", fontsize=30, weight="bold")
        ax.set_xlim(0, 8.5); ax.set_ylim(8.5, 0); ax.set_aspect("equal"); ax.axis("off")
    fig.legend(handles=[Rectangle((0, 0), 1, 1, fill=False, ec="green", lw=3),
                        Rectangle((0, 0), 1, 1, fill=False, ec="red", lw=3, ls="--"),
                        Rectangle((0, 0), 1, 1, color="gold", alpha=.6)],
               labels=["กรอบเฉลย (คนวาด)", "กรอบที่โมเดลทาย", "พื้นที่ซ้อนทับ"],
               loc="lower center", ncol=3, fontsize=24, frameon=False, bbox_to_anchor=(.5, -.08))
    save(fig, "iou.png")


# 10. YOLO26 results ---------------------------------------------------------
def yolo_results():
    from ultralytics import YOLO
    det = YOLO(str(MODELS / "yolo26n.pt"))
    r = det.predict(BUS, conf=.25, verbose=False)[0]
    cv2.imwrite(str(OUT / "res_detect_bus.jpg"), r.plot(line_width=3))
    r = det.predict(ZID, conf=.25, verbose=False)[0]
    cv2.imwrite(str(OUT / "res_detect_zidane.jpg"), r.plot(line_width=3))
    # confidence comparison
    for c in (0.03, 0.25, 0.85):
        r = det.predict(BUS, conf=c, verbose=False)[0]
        cv2.imwrite(str(OUT / f"res_conf_{int(c*100)}.jpg"), r.plot(line_width=3))
        print("conf", c, len(r.boxes))
    # classes filter (person only)
    r = det.predict(BUS, conf=.25, classes=[0], verbose=False)[0]
    cv2.imwrite(str(OUT / "res_person_only.jpg"), r.plot(line_width=3))
    seg = YOLO(str(MODELS / "yolo26n-seg.pt")).predict(BUS, verbose=False)[0]
    cv2.imwrite(str(OUT / "res_seg_bus.jpg"), seg.plot(line_width=3))
    pose = YOLO(str(MODELS / "yolo26n-pose.pt")).predict(BUS, verbose=False)[0]
    cv2.imwrite(str(OUT / "res_pose_bus.jpg"), pose.plot(line_width=3))
    pose = YOLO(str(MODELS / "yolo26n-pose.pt")).predict(ZID, verbose=False)[0]
    cv2.imwrite(str(OUT / "res_pose_zidane.jpg"), pose.plot(line_width=3))
    cls = YOLO(str(MODELS / "yolo26n-cls.pt")).predict(BUS, verbose=False)[0]
    cv2.imwrite(str(OUT / "res_cls_bus.jpg"), cls.plot())
    obb = YOLO(str(MODELS / "yolo26n-obb.pt")).predict(BOATS, verbose=False)[0]
    cv2.imwrite(str(OUT / "res_obb_boats.jpg"), obb.plot(line_width=2))
    print("obb", len(obb.obb))
    # NMS illustration: jittered duplicate boxes around one person
    r = det.predict(BUS, conf=.5, classes=[0], verbose=False)[0]
    b = r.boxes.xyxy[0].tolist()
    img1 = BUS.copy(); rng = np.random.default_rng(3)
    confs = [0.91, 0.84, 0.77, 0.68, 0.55, 0.43]
    for k, c in enumerate(confs):
        j = rng.normal(0, 14, 4) if k else np.zeros(4)
        x1, y1, x2, y2 = (np.array(b) + j).astype(int)
        col = (0, 200, 0) if k == 0 else (0, 0, 255)
        cv2.rectangle(img1, (x1, y1), (x2, y2), col, 3)
        cv2.putText(img1, f"{c:.2f}", (x1 + 4, y1 + 30 + k * 34), cv2.FONT_HERSHEY_SIMPLEX, 1.0, col, 3)
    img2 = BUS.copy(); x1, y1, x2, y2 = map(int, b)
    cv2.rectangle(img2, (x1, y1), (x2, y2), (0, 200, 0), 4)
    cv2.putText(img2, "person 0.91", (x1 + 4, y1 + 30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 200, 0), 3)
    crop = lambda im: im[max(int(b[1]) - 80, 0):int(b[3]) + 60, max(int(b[0]) - 80, 0):int(b[2]) + 80]
    cv2.imwrite(str(OUT / "nms_before.jpg"), crop(img1))
    cv2.imwrite(str(OUT / "nms_after.jpg"), crop(img2))


# 11. precision / recall illustration ---------------------------------------
def fig_pr():
    fig, ax = plt.subplots(figsize=(14, 4.8))
    # 8 real apples; model finds 6 correct, 2 wrong (FP), misses 2 (FN)
    items = ["TP"] * 6 + ["FN"] * 2 + ["FP"] * 2
    colors = {"TP": "#2e7d32", "FN": "#ef6c00", "FP": "#c62828"}
    labels = {"TP": "ทายถูก\n(TP)", "FN": "มองไม่เห็น\n(FN)", "FP": "ทายผิด\n(FP)"}
    for i, t in enumerate(items):
        x = i * 1.35
        if t != "FP":
            ax.add_patch(plt.Circle((x + .5, .5), .42, color="#e53935"))
            ax.plot([x + .5, x + .58], [.92, 1.12], color="#5d4037", lw=4)
        else:
            ax.add_patch(plt.Circle((x + .5, .5), .42, color="#ffb300"))
        if t != "FN":
            ax.add_patch(Rectangle((x, 0), 1, 1.15, fill=False, ec=colors[t], lw=4))
        ax.text(x + .5, -.25, labels[t], ha="center", va="top", fontsize=22, color=colors[t], weight="bold")
    ax.set_xlim(-.3, len(items) * 1.35); ax.set_ylim(-1.2, 1.4); ax.set_aspect("equal"); ax.axis("off")
    save(fig, "precision_recall.png")


if __name__ == "__main__":
    fig_pixel_zoom(); fig_rgb(); fig_color_mix(); fig_gray(); fig_resolution(); fig_coords()
    fig_conv_grid(); fig_filters_real(); fig_feature_maps(); fig_augment(); fig_iou(); fig_pr()
    yolo_results()
