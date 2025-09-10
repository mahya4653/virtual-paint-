import cv2
import mediapipe as mp
import pyautogui
import math
import subprocess
import time
import numpy as np



# mediapipe hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# کیبورد QWERTY
keyboard_layout = [
    list("QWERTYUIOP"),
    list("ASDFGHJKL"),
    list("ZXCVBNM")
]

# دکمه‌های ویژه
button_w, button_h = 60, 60   # کوچیک‌تر شد که جا بشه
typed_text = ""
last_key = None

cap = cv2.VideoCapture(0)
cap.set(3, 1280)  # عرض بیشتر
cap.set(4, 720)   # ارتفاع بیشتر

with mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
) as hands:

    while True:
        success, img = cap.read()
        if not success:
            break
        img = cv2.flip(img, 1)
        h, w, c = img.shape

        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_img)

        # رسم کیبورد
        key_positions = {}
        start_x, start_y = 50, 150   # کیبورد بالاتر
        for row_index, row in enumerate(keyboard_layout):
            for col_index, key in enumerate(row):
                x = start_x + col_index * (button_w + 10)
                y = start_y + row_index * (button_h + 10)
                cv2.rectangle(img, (x, y), (x + button_w, y + button_h), (255, 0, 0), -1)
                cv2.putText(img, key, (x + 15, y + 40), cv2.FONT_HERSHEY_SIMPLEX,
                            1, (255, 255, 255), 2)
                key_positions[key] = (x, y, x + button_w, y + button_h)

        # دکمه SPACE
        x, y = start_x, start_y + 3 * (button_h + 10)
        space_w = button_w * 5 + 40
        cv2.rectangle(img, (x, y), (x + space_w, y + button_h), (255, 0, 0), -1)
        cv2.putText(img, "SPACE", (x + 20, y + 40), cv2.FONT_HERSHEY_SIMPLEX,
                    1, (255, 255, 255), 2)
        key_positions["SPACE"] = (x, y, x + space_w, y + button_h)

        # دکمه BACK
        x2 = start_x + space_w + 20
        cv2.rectangle(img, (x2, y), (x2 + button_w * 2, y + button_h), (255, 0, 0), -1)
        cv2.putText(img, "BACK", (x2 + 5, y + 40), cv2.FONT_HERSHEY_SIMPLEX,
                    1, (255, 255, 255), 2)
        key_positions["BACK"] = (x2, y, x2 + button_w * 2, y + button_h)

        # دست
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                mp_drawing.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                x1, y1 = int(hand_landmarks.landmark[8].x * w), int(hand_landmarks.landmark[8].y * h)
                x2, y2 = int(hand_landmarks.landmark[12].x * w), int(hand_landmarks.landmark[12].y * h)

                cv2.circle(img, (x1, y1), 10, (0, 255, 0), cv2.FILLED)
                cv2.circle(img, (x2, y2), 10, (0, 0, 255), cv2.FILLED)
                cv2.line(img, (x1, y1), (x2, y2), (255, 255, 0), 3)

                distance = math.hypot(x2 - x1, y2 - y1)

                if distance < 40:
                    for key, (x1b, y1b, x2b, y2b) in key_positions.items():
                        if x1b < x1 < x2b and y1b < y1 < y2b:
                            cv2.rectangle(img, (x1b, y1b), (x2b, y2b), (0, 255, 0), -1)
                            cv2.putText(img, key, (x1b + 15, y1b + 40), cv2.FONT_HERSHEY_SIMPLEX,
                                        1, (255, 255, 255), 2)

                            if last_key != key:
                                if key == "SPACE":
                                    typed_text += " "
                                    pyautogui.typewrite(" ")
                                elif key == "BACK":
                                    typed_text = typed_text[:-1]
                                    pyautogui.press("backspace")
                                else:
                                    typed_text += key
                                    pyautogui.typewrite(key)
                                last_key = key
                            break
                else:
                    last_key = None

        cv2.putText(img, typed_text, (50, 100), cv2.FONT_HERSHEY_SIMPLEX,
                    2, (0, 0, 0), 5)

        cv2.imshow("Virtual Keyboard", img)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

cap.release()
cv2.destroyAllWindows()