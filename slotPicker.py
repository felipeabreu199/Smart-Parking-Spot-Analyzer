import cv2
import pickle
import numpy as np

img = cv2.imread('ParkingPicture.png')
posList = []

# approximated slot size
width = 60
height = 90
inclination = 60

def mouseClick(event, x, y, flags, stop):
    # Left click → normal slot
    if event == cv2.EVENT_LBUTTONDOWN:
        pts = np.array([
            [x, y],                                 # top left
            [x + width, y],                         # top right
            [x + width - inclination, y + height],  # bottom right
            [x - inclination, y + height]           # bottom left
        ], np.int32)
        posList.append(pts)
        print(f"Normal slot added: {len(posList)}")

    # Right click → mirrored slot
    if event == cv2.EVENT_RBUTTONDOWN:
        pts = np.array([
            [x, y],                                 # top left
            [x + width, y],                         # top right
            [x + width + inclination, y + height],  # bottom right (mirrored)
            [x + inclination, y + height]           # bottom left (mirrored)
        ], np.int32)
        posList.append(pts)
        print(f"Mirrored slot added: {len(posList)}")

    # Middle click → delete slot
    if event == cv2.EVENT_MBUTTONDOWN:
        for i, pts in enumerate(posList):
            if cv2.pointPolygonTest(pts, (x, y), False) >= 0:
                posList.pop(i)
                print(f"Slot removed. Total: {len(posList)}")
                break

while True:
    imgCopy = img.copy()

    # Draw all slots
    for pts in posList:
        cv2.polylines(imgCopy, [pts], isClosed=True, color=(0, 0, 255), thickness=2)

    cv2.imshow("Select the slots", imgCopy)
    cv2.setMouseCallback("Select the slots", mouseClick)

    key = cv2.waitKey(1)
    if key == ord('s'):  # press 's' to save
        with open('CarParkPos', 'wb') as f:
            pickle.dump(posList, f)
        print("Positions saved!")
        break
    if key == ord('q'):
        break

cv2.destroyAllWindows()