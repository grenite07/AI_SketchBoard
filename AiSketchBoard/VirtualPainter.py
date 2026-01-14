import cv2
import numpy as np
import time
import os
from cvzone.HandTrackingModule import HandDetector

# --- 1. SETUP ---
brushThickness = 15
eraserThickness = 50

# Folder for saving (Optional)
folderPath = "Header" 

cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

detector = HandDetector(detectionCon=0.85, maxHands=1)

# --- 2. VARIABLES ---
drawColor = (255, 0, 255) # Default Color (Purple)
xp, yp = 0, 0 # Previous coordinates (to connect lines)
imgCanvas = np.zeros((720, 1280, 3), np.uint8) # The virtual black board

# --- 3. UI FUNCTIONS ---
def drawHeader(img, color):
    # This function draws the UI boxes at the top of the screen
    # Draw Eraser Box
    cv2.rectangle(img, (50, 10), (250, 100), (0, 0, 0), cv2.FILLED)
    cv2.putText(img, "ERASER", (105, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
    # Draw Blue Box
    cv2.rectangle(img, (350, 10), (550, 100), (255, 0, 0), cv2.FILLED)
    cv2.putText(img, "BLUE", (410, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    # Draw Green Box
    cv2.rectangle(img, (650, 10), (850, 100), (0, 255, 0), cv2.FILLED)
    cv2.putText(img, "GREEN", (705, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    # Draw Red Box
    cv2.rectangle(img, (950, 10), (1150, 100), (0, 0, 255), cv2.FILLED)
    cv2.putText(img, "RED", (1015, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    # Draw current selection indicator
    cv2.circle(img, (1230, 55), 30, color, cv2.FILLED)
    cv2.circle(img, (1230, 55), 33, (255, 255, 255), 3)

while True:
    # 1. Import image
    success, img = cap.read()
    img = cv2.flip(img, 1) # Mirror

    # 2. Find Hand Landmarks
    hands, img = detector.findHands(img, flipType=False)

    # 3. Draw Header
    drawHeader(img, drawColor)

    if hands:
        lmList = hands[0]['lmList']
        
        # Tip of Index and Middle Finger
        x1, y1 = lmList[8][0], lmList[8][1] # Index
        x2, y2 = lmList[12][0], lmList[12][1] # Middle

        # 4. Check which fingers are up
        fingers = detector.fingersUp(hands[0])
        # fingers[1] is Index, fingers[2] is Middle

        # --- SELECTION MODE (Two Fingers Up) ---
        if fingers[1] and fingers[2]:
            xp, yp = 0, 0 # Reset drawing history
            
            print("Selection Mode")
            # Draw cursor to show we are in selection mode
            cv2.rectangle(img, (x1, y1 - 25), (x2, y2 + 25), drawColor, cv2.FILLED)

            # Check if clicking on Header
            if y1 < 125:
                if 50 < x1 < 250: # Eraser
                    drawColor = (0, 0, 0)
                elif 350 < x1 < 550: # Blue
                    drawColor = (255, 0, 0)
                elif 650 < x1 < 850: # Green
                    drawColor = (0, 255, 0)
                elif 950 < x1 < 1150: # Red
                    drawColor = (0, 0, 255)

        # --- DRAWING MODE (Index Finger Only) ---
        if fingers[1] and not fingers[2]:
            cv2.circle(img, (x1, y1), 15, drawColor, cv2.FILLED)
            print("Drawing Mode")
            
            # If line is just starting, set start point to current point
            if xp == 0 and yp == 0:
                xp, yp = x1, y1

            # Draw lines
            if drawColor == (0, 0, 0): # Eraser logic
                cv2.line(img, (xp, yp), (x1, y1), drawColor, eraserThickness)
                cv2.line(imgCanvas, (xp, yp), (x1, y1), drawColor, eraserThickness)
            else: # Brush logic
                cv2.line(img, (xp, yp), (x1, y1), drawColor, brushThickness)
                cv2.line(imgCanvas, (xp, yp), (x1, y1), drawColor, brushThickness)

            # Update previous position
            xp, yp = x1, y1
        
        # Reset if hand leaves frame or gesture changes
        if not (fingers[1] and not fingers[2]):
             xp, yp = 0, 0

    # --- IMAGE MERGING MAGIC ---
    # We need to turn the black canvas into a mask so it overlays properly
    
    # 1. Create a gray version of the canvas
    imgGray = cv2.cvtColor(imgCanvas, cv2.COLOR_BGR2GRAY)
    
    # 2. Find where we drew (where colors are NOT black)
    _, imgInv = cv2.threshold(imgGray, 50, 255, cv2.THRESH_BINARY_INV)
    
    # 3. Convert inverse back to color so we can combine
    imgInv = cv2.cvtColor(imgInv, cv2.COLOR_GRAY2BGR)
    
    # 4. Black out the drawing area on the webcam image
    img = cv2.bitwise_and(img, imgInv)
    
    # 5. Add the drawing colors to the webcam image
    img = cv2.bitwise_or(img, imgCanvas)

    cv2.imshow("AI Sketchboard", img)
    # cv2.imshow("Canvas", imgCanvas) # Uncomment this to see the canvas separately!
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break