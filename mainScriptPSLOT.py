import cv2
import pickle
import numpy as np

# Load the parking slot positions
with open('CarParkPos', 'rb') as f:
    posList = pickle.load(f)

cap = cv2.VideoCapture('parkingslotvideo.mp4')

OCCUPATION_THRESHOLD = 65  # % of pixels to consider occupied

BLUR_VAL = 5
THRESH_BLOCK = 25
THRESH_C = 16
DILATE_KERNEL = 15
DILATE_ITER = 2

def preProcess(img):
    imgGray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    imgBlur = cv2.GaussianBlur(imgGray, (3, 3), 1)
    imgThreshold = cv2.adaptiveThreshold(imgBlur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                          cv2.THRESH_BINARY_INV, THRESH_BLOCK, THRESH_C)
    imgMedian = cv2.medianBlur(imgThreshold, BLUR_VAL)
    kernel = np.ones((DILATE_KERNEL, DILATE_KERNEL), np.uint8)
    imgDilate = cv2.dilate(imgMedian, kernel, iterations=DILATE_ITER)
    return imgDilate


def checkParkingSpace(img, imgProcessed):
    freeCounter = 0

    for pts in posList:
        mask = np.zeros(imgProcessed.shape, dtype=np.uint8)
        cv2.fillPoly(mask, [pts], 255)
        maskedCrop = cv2.bitwise_and(imgProcessed, mask)

        count = cv2.countNonZero(maskedCrop)
        area = cv2.contourArea(pts)
        occupancyPercent = (count / area) * 100 if area > 0 else 0

        if occupancyPercent < OCCUPATION_THRESHOLD:
            color = (0, 255, 0)   # green = free
            freeCounter += 1
        else:
            color = (0, 0, 255)   # red = occupied

        cv2.polylines(img, [pts], isClosed=True, color=color, thickness=2)

    totalSlots = len(posList)
    occupiedSlots = totalSlots - freeCounter

    cv2.rectangle(img, (30, 15), (400, 100), (0, 0, 0), cv2.FILLED)
    cv2.putText(img, f'FREE SLOTS: {freeCounter}/{totalSlots}', (40, 45),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    cv2.putText(img, f'SLOTS OCCUPIED: {occupiedSlots}/{totalSlots}', (40, 85),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)


while True:
    success, img = cap.read()

    if not success:
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        continue

    imgProcessed = preProcess(img)
    checkParkingSpace(img, imgProcessed)

    cv2.imshow("Parking", img)

    if cv2.waitKey(40) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()