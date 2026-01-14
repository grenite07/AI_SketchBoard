import cv2
import numpy as np
import time
import os
from cvzone.HandTrackingModule import HandDetector


brushThickness = 15
eraserThickness = 50


folderPath = "Header" 

cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

detector = HandDetector(detectionCon=0.85, maxHands=1)


drawColor = (255, 0, 255) 
xp, yp = 0, 0 
imgCanvas = np.zeros((720, 1280, 3), np.uint8) 

def drawHeader(img, color):
    
    cv2.rectangle(img, (50, 10), (250, 100), (0, 0, 0), cv2.FILLED)
    cv2.putText(img, "ERASER", (105, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
  
    cv2.rectangle(img, (350, 10), (550, 100), (255, 0, 0), cv2.FILLED)
    cv2.putText(img, "BLUE", (410, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    
    cv2.rectangle(img, (650, 10), (850, 100), (0, 255, 0), cv2.FILLED)
    cv2.putText(img, "GREEN", (705, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    
    cv2.rectangle(img, (950, 10), (1150, 100), (0, 0, 255), cv2.FILLED)
    cv2.putText(img, "RED", (1015, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    
    cv2.circle(img, (1230, 55), 30, color, cv2.FILLED)
    cv2.circle(img, (1230, 55), 33, (255, 255, 255), 3)

while True:
 
    success, img = cap.read()
    img = cv2.flip(img, 1) # Mirror

    hands, img = detector.findHands(img, flipType=False)

   
    drawHeader(img, drawColor)

    if hands:
        lmList = hands[0]['lmList']
        
        
        x1, y1 = lmList[8][0], lmList[8][1] 
        x2, y2 = lmList[12][0], lmList[12][1] 

       
        fingers = detector.fingersUp(hands[0])
      
        if fingers[1] and fingers[2]:
            xp, yp = 0, 0 
            
            print("Selection Mode")
            
            cv2.rectangle(img, (x1, y1 - 25), (x2, y2 + 25), drawColor, cv2.FILLED)

           r
            if y1 < 125:
                if 50 < x1 < 250: # Eraser
                    drawColor = (0, 0, 0)
                elif 350 < x1 < 550: # Blue
                    drawColor = (255, 0, 0)
                elif 650 < x1 < 850: # Green
                    drawColor = (0, 255, 0)
                elif 950 < x1 < 1150: # Red
                    drawColor = (0, 0, 255)

        if fingers[1] and not fingers[2]:
            cv2.circle(img, (x1, y1), 15, drawColor, cv2.FILLED)
            print("Drawing Mode")
            
            if xp == 0 and yp == 0:
                xp, yp = x1, y1

       
            if drawColor == (0, 0, 0):
                cv2.line(img, (xp, yp), (x1, y1), drawColor, eraserThickness)
                cv2.line(imgCanvas, (xp, yp), (x1, y1), drawColor, eraserThickness)
            else: 
                cv2.line(img, (xp, yp), (x1, y1), drawColor, brushThickness)
                cv2.line(imgCanvas, (xp, yp), (x1, y1), drawColor, brushThickness)

          
            xp, yp = x1, y1
        
      
        if not (fingers[1] and not fingers[2]):
             xp, yp = 0, 0

   
    imgGray = cv2.cvtColor(imgCanvas, cv2.COLOR_BGR2GRAY)
    
    _, imgInv = cv2.threshold(imgGray, 50, 255, cv2.THRESH_BINARY_INV)
    
   
    imgInv = cv2.cvtColor(imgInv, cv2.COLOR_GRAY2BGR)
    
   
    img = cv2.bitwise_and(img, imgInv)
    

    img = cv2.bitwise_or(img, imgCanvas)

    cv2.imshow("AI Sketchboard", img)

    
    if cv2.waitKey(1) & 0xFF == ord('q'):

        break
