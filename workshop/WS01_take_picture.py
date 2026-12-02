import cv2
import os

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

obj1_count = 1
obj2_count = 21
obj3_count = 41

def save_img(choice):
    global obj1_count, obj2_count, obj3_count
    
    if choice == 1:
        filename = f'image{obj1_count:02}.jpg'
    elif choice == 2:
        filename = f'image{obj2_count:02}.jpg'
    elif choice == 3:
        filename = f'image{obj3_count:02}.jpg'
            
    filepath = os.path.join('detection_dataset', filename)
    cv2.imwrite(filepath, img)
    print(f'saved {filename} to {filepath}')

    if choice == 1 and obj1_count < 20:
        obj1_count += 1
    else:
        obj1_count = 1
    if choice == 2 and obj2_count < 40:
        obj2_count += 1
    else:
        obj2_count = 21
    if choice == 3 and obj3_count < 60:
        obj3_count +=1
    else:
        obj3_count = 41
     
while cap.isOpened():
    ret, img = cap.read()
    img = cv2.flip(img, 1)
    
    if not ret:
        break

    cv2.imshow('WS01 : Take a picture', img)

    key = cv2.waitKey(1)
    if key == ord('q'):
        break
    elif key == ord('a'):
        save_img(1)
    elif key == ord('s'):
        save_img(2)
    elif key == ord('d'):
        save_img(3)

cap.release()
cv2.destroyAllWindows()
