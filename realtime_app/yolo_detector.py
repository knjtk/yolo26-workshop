"""YOLO Realtime Detector

Simple Windows GUI for running an Ultralytics YOLO model (.pt) on a webcam
or a video file in real time. Students only need to pick the model file
they trained (for example best.pt) and press Start.

Supports every Ultralytics task: detect, segment, classify, pose, obb.
"""

import json
import os
import queue
import sys
import threading
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "1")  # never try to download/update at runtime

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import cv2
from PIL import Image, ImageTk

APP_NAME = "YOLO Realtime Detector"
APP_VERSION = "1.0"
CONFIG_PATH = Path(os.environ.get("APPDATA", Path.home())) / "YOLO-Detector" / "config.json"
SNAPSHOT_DIR = Path.home() / "Pictures" / "YOLO-Detector"
MAX_CAMERAS = 5
FONT = ("Leelawadee UI", 10)
FONT_BOLD = ("Leelawadee UI", 11, "bold")


def load_config():
    try:
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_config(cfg):
    try:
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


def open_capture(source):
    """Open a camera index or a video file path."""
    if isinstance(source, int) and sys.platform == "win32":
        cap = cv2.VideoCapture(source, cv2.CAP_DSHOW)
        if cap.isOpened():
            return cap
        cap.release()
    return cv2.VideoCapture(source)


def count_objects(result):
    """Return Counter of class names found in one Ultralytics result."""
    names = result.names
    if getattr(result, "probs", None) is not None:  # classify
        top1 = int(result.probs.top1)
        return Counter({f"{names[top1]} ({float(result.probs.top1conf) * 100:.0f}%)": 1})
    boxes = result.obb if getattr(result, "obb", None) is not None else result.boxes
    if boxes is None or boxes.cls is None:
        return Counter()
    return Counter(names[int(c)] for c in boxes.cls.tolist())


class Worker(threading.Thread):
    """Reads frames, runs the model, pushes annotated frames to a queue."""

    def __init__(self, model, source, settings, out_queue):
        super().__init__(daemon=True)
        self.model = model
        self.source = source
        self.settings = settings  # dict shared with GUI (conf, mirror)
        self.out_queue = out_queue
        self.stop_event = threading.Event()

    def run(self):
        cap = open_capture(self.source)
        if not cap.isOpened():
            self.out_queue.put(("error", "เปิดกล้อง/วิดีโอไม่ได้ ลองเลือกกล้องตัวอื่น"))
            return
        is_file = not isinstance(self.source, int)
        last = time.perf_counter()
        fps = 0.0
        try:
            while not self.stop_event.is_set():
                ok, frame = cap.read()
                if not ok:
                    if is_file:
                        self.out_queue.put(("info", "วิดีโอเล่นจบแล้ว"))
                    else:
                        self.out_queue.put(("error", "อ่านภาพจากกล้องไม่ได้"))
                    break
                if self.settings["mirror"] and not is_file:
                    frame = cv2.flip(frame, 1)
                result = self.model.predict(
                    frame, conf=self.settings["conf"], device="cpu", verbose=False
                )[0]
                annotated = result.plot()
                now = time.perf_counter()
                fps = 0.9 * fps + 0.1 * (1.0 / max(now - last, 1e-6)) if fps else 1.0 / max(now - last, 1e-6)
                last = now
                # keep only the newest frame so the display never lags
                try:
                    self.out_queue.get_nowait()
                except queue.Empty:
                    pass
                self.out_queue.put(("frame", annotated, fps, count_objects(result)))
        except Exception as exc:  # show any runtime error in the GUI
            self.out_queue.put(("error", f"เกิดข้อผิดพลาด: {exc}"))
        finally:
            cap.release()
            self.out_queue.put(("stopped",))


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("1100x700")
        self.minsize(900, 560)

        self.cfg = load_config()
        self.model = None
        self.model_path = None
        self.worker = None
        self.queue = queue.Queue()
        self.settings = {"conf": float(self.cfg.get("conf", 0.5)), "mirror": bool(self.cfg.get("mirror", True))}
        self.last_frame = None
        self.video_path = None

        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.after(30, self.poll_queue)

        last_model = self.cfg.get("model")
        if last_model and Path(last_model).exists():
            self.after(100, lambda: self.load_model(last_model))

    # ---------- UI ----------
    def _build_ui(self):
        style = ttk.Style(self)
        style.configure(".", font=FONT)
        style.configure("Big.TButton", font=FONT_BOLD, padding=6)

        side = ttk.Frame(self, padding=10)
        side.pack(side=tk.LEFT, fill=tk.Y)

        ttk.Label(side, text="1. โมเดล", font=FONT_BOLD).pack(anchor="w")
        ttk.Button(side, text="เลือกไฟล์โมเดล (.pt)", command=self.choose_model).pack(fill=tk.X, pady=(4, 2))
        self.model_label = ttk.Label(side, text="ยังไม่ได้เลือกโมเดล", wraplength=230, foreground="#a33")
        self.model_label.pack(anchor="w", pady=(0, 10))

        ttk.Label(side, text="2. แหล่งภาพ", font=FONT_BOLD).pack(anchor="w")
        sources = [f"กล้อง {i}" for i in range(MAX_CAMERAS)] + ["ไฟล์วิดีโอ..."]
        self.source_var = tk.StringVar(value=self.cfg.get("source", "กล้อง 0"))
        if self.source_var.get() not in sources:
            self.source_var.set("กล้อง 0")
        self.source_box = ttk.Combobox(side, values=sources, textvariable=self.source_var, state="readonly")
        self.source_box.pack(fill=tk.X, pady=(4, 2))
        self.source_box.bind("<<ComboboxSelected>>", self.on_source_change)
        self.video_label = ttk.Label(side, text="", wraplength=230)
        self.video_label.pack(anchor="w")
        self.mirror_var = tk.BooleanVar(value=self.settings["mirror"])
        ttk.Checkbutton(side, text="กลับด้านภาพ (กระจก)", variable=self.mirror_var,
                        command=self.on_mirror).pack(anchor="w", pady=(2, 10))

        ttk.Label(side, text="3. ค่าความมั่นใจขั้นต่ำ (confidence)", font=FONT_BOLD).pack(anchor="w")
        self.conf_var = tk.DoubleVar(value=self.settings["conf"])
        self.conf_text = ttk.Label(side, text=f"{self.settings['conf']:.2f}")
        ttk.Scale(side, from_=0.05, to=0.95, variable=self.conf_var,
                  command=self.on_conf).pack(fill=tk.X, pady=(4, 0))
        self.conf_text.pack(anchor="e", pady=(0, 10))

        self.start_btn = ttk.Button(side, text="▶ เริ่มตรวจจับ", style="Big.TButton", command=self.toggle)
        self.start_btn.pack(fill=tk.X, pady=(4, 4))
        ttk.Button(side, text="📷 บันทึกภาพ", command=self.snapshot).pack(fill=tk.X)

        ttk.Separator(side).pack(fill=tk.X, pady=10)
        self.fps_label = ttk.Label(side, text="FPS: -", font=FONT_BOLD)
        self.fps_label.pack(anchor="w")
        ttk.Label(side, text="วัตถุที่พบ:", font=FONT_BOLD).pack(anchor="w", pady=(6, 0))
        self.count_text = tk.Text(side, width=30, height=12, font=FONT, state="disabled",
                                  relief="flat", background=self.cget("background"))
        self.count_text.pack(fill=tk.BOTH, expand=True)

        self.status = ttk.Label(self, text="เลือกโมเดลแล้วกด เริ่มตรวจจับ", anchor="w", padding=(10, 4))
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

        self.canvas = tk.Label(self, background="#111")
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    # ---------- actions ----------
    def choose_model(self):
        start_dir = str(Path(self.cfg["model"]).parent) if self.cfg.get("model") else str(Path.home())
        path = filedialog.askopenfilename(
            title="เลือกไฟล์โมเดล YOLO", initialdir=start_dir,
            filetypes=[("YOLO model", "*.pt"), ("All files", "*.*")])
        if path:
            self.load_model(path)

    def load_model(self, path):
        if self.worker:
            self.stop()
        self.set_status("กำลังโหลดโมเดล...")
        self.config(cursor="watch")
        self.update_idletasks()
        try:
            from ultralytics import YOLO  # heavy import, do it lazily
            model = YOLO(path)
            names = model.names
        except Exception as exc:
            self.config(cursor="")
            messagebox.showerror(APP_NAME, f"โหลดโมเดลไม่สำเร็จ\n\n{exc}")
            self.set_status("โหลดโมเดลไม่สำเร็จ")
            return
        self.config(cursor="")
        self.model, self.model_path = model, path
        self.cfg["model"] = path
        save_config(self.cfg)
        class_list = ", ".join(list(names.values())[:8]) + (" ..." if len(names) > 8 else "")
        self.model_label.config(
            text=f"{Path(path).name}\nงาน: {model.task}  |  {len(names)} คลาส\n{class_list}",
            foreground="#262")
        self.set_status(f"โหลดโมเดล {Path(path).name} แล้ว กด เริ่มตรวจจับ")

    def on_source_change(self, _event=None):
        if self.source_var.get() == "ไฟล์วิดีโอ...":
            path = filedialog.askopenfilename(
                title="เลือกไฟล์วิดีโอ",
                filetypes=[("Video", "*.mp4 *.avi *.mov *.mkv *.wmv"), ("All files", "*.*")])
            if path:
                self.video_path = path
                self.video_label.config(text=Path(path).name)
            else:
                self.source_var.set("กล้อง 0")
                self.video_label.config(text="")
        else:
            self.video_label.config(text="")
        self.cfg["source"] = self.source_var.get() if self.source_var.get() != "ไฟล์วิดีโอ..." else "กล้อง 0"
        save_config(self.cfg)

    def on_mirror(self):
        self.settings["mirror"] = self.mirror_var.get()
        self.cfg["mirror"] = self.settings["mirror"]
        save_config(self.cfg)

    def on_conf(self, _value=None):
        value = round(self.conf_var.get(), 2)
        self.settings["conf"] = value
        self.conf_text.config(text=f"{value:.2f}")
        self.cfg["conf"] = value
        save_config(self.cfg)

    def toggle(self):
        if self.worker:
            self.stop()
        else:
            self.start()

    def start(self):
        if self.model is None:
            messagebox.showinfo(APP_NAME, "กรุณาเลือกไฟล์โมเดล (.pt) ก่อน")
            return
        if self.source_var.get() == "ไฟล์วิดีโอ...":
            if not self.video_path:
                messagebox.showinfo(APP_NAME, "กรุณาเลือกไฟล์วิดีโอ")
                return
            source = self.video_path
        else:
            source = int(self.source_var.get().split()[-1])
        self.worker = Worker(self.model, source, self.settings, self.queue)
        self.worker.start()
        self.start_btn.config(text="■ หยุด")
        self.source_box.config(state="disabled")
        self.set_status("กำลังตรวจจับ... (ครั้งแรกอาจช้า 2-3 วินาที)")

    def stop(self):
        if self.worker:
            self.worker.stop_event.set()
            self.worker.join(timeout=3)
            self.worker = None
        self.start_btn.config(text="▶ เริ่มตรวจจับ")
        self.source_box.config(state="readonly")

    def snapshot(self):
        if self.last_frame is None:
            messagebox.showinfo(APP_NAME, "ยังไม่มีภาพให้บันทึก")
            return
        SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
        path = SNAPSHOT_DIR / f"yolo_{datetime.now():%Y%m%d_%H%M%S}.jpg"
        ok, buf = cv2.imencode(".jpg", self.last_frame)  # imencode handles non-ASCII paths
        if ok:
            path.write_bytes(buf.tobytes())
            self.set_status(f"บันทึกภาพแล้ว: {path}")

    def set_status(self, text):
        self.status.config(text=text)

    # ---------- frame loop ----------
    def poll_queue(self):
        try:
            while True:
                msg = self.queue.get_nowait()
                kind = msg[0]
                if kind == "frame":
                    _, frame, fps, counts = msg
                    self.last_frame = frame
                    self.show_frame(frame)
                    self.fps_label.config(text=f"FPS: {fps:.1f}")
                    self.show_counts(counts)
                elif kind == "error":
                    self.stop()
                    messagebox.showerror(APP_NAME, msg[1])
                    self.set_status(msg[1])
                elif kind == "info":
                    self.set_status(msg[1])
                elif kind == "stopped":
                    if self.worker and not self.worker.is_alive():
                        self.stop()
        except queue.Empty:
            pass
        self.after(15, self.poll_queue)

    def show_frame(self, frame):
        w = max(self.canvas.winfo_width(), 1)
        h = max(self.canvas.winfo_height(), 1)
        fh, fw = frame.shape[:2]
        scale = min(w / fw, h / fh)
        if scale <= 0:
            return
        frame = cv2.resize(frame, (max(int(fw * scale), 1), max(int(fh * scale), 1)))
        image = ImageTk.PhotoImage(Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)))
        self.canvas.config(image=image)
        self.canvas.image = image  # keep reference

    def show_counts(self, counts):
        lines = [f"{name}: {n}" for name, n in counts.most_common()] or ["-"]
        total = sum(counts.values())
        text = "\n".join(lines) + (f"\n\nรวม: {total}" if total and len(counts) > 1 else "")
        self.count_text.config(state="normal")
        self.count_text.delete("1.0", tk.END)
        self.count_text.insert("1.0", text)
        self.count_text.config(state="disabled")

    def on_close(self):
        self.stop()
        self.destroy()


def selftest(model_path, image_path, log_path):
    """Headless check used after packaging: YOLO-Detector.exe --selftest model img log"""
    lines = ["start"]
    try:
        from ultralytics import YOLO
        lines.append("imported")
        model = YOLO(model_path)
        lines.append("loaded")
        img = cv2.imread(image_path)
        result = model.predict(img, conf=0.5, device="cpu", verbose=False)[0]
        result.plot()
        lines.append(f"OK task={model.task} counts={dict(count_objects(result))}")
    except BaseException as exc:
        import traceback
        lines.append("FAIL " + repr(exc))
        lines.append(traceback.format_exc())
    finally:
        Path(log_path).write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "--selftest":
        selftest(*sys.argv[2:5])
    else:
        App().mainloop()
