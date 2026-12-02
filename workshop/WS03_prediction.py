from ultralytics import YOLO
import cv2

cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)
model = YOLO('best.pt')

while cap.isOpened():
    ret, img = cap.read()
    img = cv2.flip(img, 1)

    if not ret:
        break

    results = model(img, device='cpu', verbose=False)

    for result in results:
        for boxes in result.boxes:
            x1, y1, x2, y2 = map(int, boxes.xyxy[0].tolist())
            class_id = int(boxes.cls[0])
            conf = float(boxes.conf[0]*100)
            label = f"{result.names[class_id]} {conf:.2f}%"

            (text_w, text_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)
            cv2.rectangle(img, (x1, y1), (x2, y2), (255, 0, 0), 2)
            cv2.rectangle(img, (x1, y1 - text_h - 10), (x1 + text_w, y1), (255, 0, 0), -1)
            cv2.putText(img, label, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

    cv2.imshow("WS203 : Prediction", img)

    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
