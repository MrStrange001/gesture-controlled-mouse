import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import time
from collections import deque

# Setup
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.8)
cap = cv2.VideoCapture(0)

pyautogui.FAILSAFE = False
screen_w, screen_h = pyautogui.size()

# Movement states
prev_screen_x, prev_screen_y = pyautogui.position()
prev_hand_x, prev_hand_y = None, None
smoothed_cx, smoothed_cy = None, None
dx_accumulator, dy_accumulator = 0.0, 0.0

# Tuning
smoothing_alpha = 0.4
noise_threshold = 0.5
intensity_x = (7.8, 7.2)
intensity_y = (7.5, 7.0)
click_cooldown = 0.5

fist_active = False
last_click_time = 0
action_text = ""
prev_frame_time = time.time()
fist_index_click_times = deque(maxlen=2)
palm_index_click_times = deque(maxlen=2)

# New: Long press state tracking
long_press_started = False
gesture_start_time = 0

def fingers_up(hand):
    lm = hand.landmark
    tips = [4, 8, 12, 16, 20]
    fingers = []
    fingers.append(lm[tips[0]].x < lm[tips[0] - 1].x)
    fingers.append(lm[tips[1]].y < lm[tips[1] - 2].y)
    fingers.append(lm[tips[2]].y < lm[tips[2] - 2].y)
    fingers.append(lm[tips[3]].y < lm[tips[3] - 2].y)
    fingers.append(lm[tips[4]].y < lm[tips[4] - 2].y)
    return fingers

while True:
    success, img = cap.read()
    if not success:
        continue

    img = cv2.flip(img, 1)
    hCam, wCam, _ = img.shape
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)
    new_frame_time = time.time()
    action_text = "Idle"

    if result.multi_hand_landmarks:
        handLms = result.multi_hand_landmarks[0]
        lmList = handLms.landmark
        mp_drawing.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)

        fingers = fingers_up(handLms)
        fingers_count = sum(fingers)

        index_up = lmList[8].y < lmList[6].y
        middle_up = lmList[12].y < lmList[10].y
        is_fist = fingers_count <= 1

        cx = lmList[9].x * wCam
        cy = lmList[9].y * hCam

        if smoothed_cx is None or smoothed_cy is None:
            smoothed_cx, smoothed_cy = cx, cy
        else:
            smoothed_cx = smoothed_cx + smoothing_alpha * (cx - smoothed_cx)
            smoothed_cy = smoothed_cy + smoothing_alpha * (cy - smoothed_cy)

        now = time.time()

        if is_fist:
            if not fist_active:
                prev_hand_x, prev_hand_y = None, None
                smoothed_cx, smoothed_cy = None, None
                dx_accumulator, dy_accumulator = 0.0, 0.0
                fist_index_click_times.clear()

            fist_active = True
            action_text = "Idle (Fist)"

            # Left Click or Long Press (Fist + Index)
            if index_up:
                if gesture_start_time == 0:
                    gesture_start_time = now

                held_duration = now - gesture_start_time

                if held_duration >= 1.5 and not long_press_started:
                    pyautogui.mouseDown()
                    action_text = "Long Press (Fist + Index)"
                    long_press_started = True
                elif held_duration < 1.5 and not long_press_started and now - last_click_time > 0.5:
                    fist_index_click_times.append(now)
                    if len(fist_index_click_times) >= 2 and (fist_index_click_times[-1] - fist_index_click_times[-2]) < 0.6:
                        pyautogui.doubleClick()
                        action_text = "Double Click (Fist + Index x2)"
                        fist_index_click_times.clear()
                    else:
                        pyautogui.click()
                        action_text = "Left Click (Fist + Index)"
                    last_click_time = now
                    gesture_start_time = 0
            else:
                if long_press_started:
                    pyautogui.mouseUp()
                long_press_started = False
                gesture_start_time = 0

            # Right Click (Fist + Middle)
            if middle_up and now - last_click_time > 0.5:
                pyautogui.rightClick()
                action_text = "Right Click (Fist + Middle)"
                last_click_time = now

        elif fingers_count >= 4:
            fist_active = False
            if prev_hand_x is not None:
                raw_dx = smoothed_cx - prev_hand_x
                raw_dy = smoothed_cy - prev_hand_y

                if abs(raw_dx) > noise_threshold or abs(raw_dy) > noise_threshold:
                    fx = intensity_x[0] if abs(raw_dx) > 4 else intensity_x[1]
                    fy = intensity_y[0] if abs(raw_dy) > 4 else intensity_y[1]

                    dx_accumulator += raw_dx * fx
                    dy_accumulator += raw_dy * fy

                    move_dx = int(dx_accumulator)
                    move_dy = int(dy_accumulator)

                    if move_dx != 0 or move_dy != 0:
                        new_x = np.clip(prev_screen_x + move_dx, 0, screen_w - 1)
                        new_y = np.clip(prev_screen_y + move_dy, 0, screen_h - 1)

                        pyautogui.moveTo(new_x, new_y, duration=0)
                        prev_screen_x, prev_screen_y = new_x, new_y

                        dx_accumulator -= move_dx
                        dy_accumulator -= move_dy

                    action_text = "Moving Cursor"
                else:
                    action_text = "Idle (Palm Still)"
            else:
                action_text = "Tracking (Palm Centered)"

            prev_hand_x, prev_hand_y = smoothed_cx, smoothed_cy

            # Left Click or Long Press (Palm + Index)
            if fingers[1] == 0 and lmList[8].y > lmList[6].y:
                if gesture_start_time == 0:
                    gesture_start_time = now

                held_duration = now - gesture_start_time

                if held_duration >= 1.5 and not long_press_started:
                    pyautogui.mouseDown()
                    action_text = "Long Press (Palm + Index)"
                    long_press_started = True
                elif held_duration < 1.5 and not long_press_started and now - last_click_time > 0.5:
                    palm_index_click_times.append(now)
                    if len(palm_index_click_times) >= 2 and (palm_index_click_times[-1] - palm_index_click_times[-2]) < 0.6:
                        pyautogui.doubleClick()
                        action_text = "Double Click (Palm + Index x2)"
                        palm_index_click_times.clear()
                    else:
                        pyautogui.click()
                        action_text = "Left Click (Palm + Index)"
                    last_click_time = now
                    gesture_start_time = 0
            else:
                if long_press_started:
                    pyautogui.mouseUp()
                long_press_started = False
                gesture_start_time = 0

            # Right Click (Palm + Middle)
            if fingers[2] == 0 and lmList[12].y > lmList[10].y and now - last_click_time > click_cooldown:
                pyautogui.rightClick()
                action_text = "Right Click (Palm + Middle)"
                last_click_time = now

        else:
            action_text = "Idle (Few Fingers)"
            if long_press_started:
                pyautogui.mouseUp()
            long_press_started = False
            gesture_start_time = 0

    else:
        action_text = "No Hand"
        if long_press_started:
            pyautogui.mouseUp()
        long_press_started = False
        gesture_start_time = 0

    cv2.rectangle(img, (0, 0), (wCam, 40), (0, 0, 0), -1)
    cv2.putText(img, f"Action: {action_text}", (10, 28),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    fps = int(1 / (new_frame_time - prev_frame_time + 1e-6))
    prev_frame_time = new_frame_time
    cv2.putText(img, f"FPS: {fps}", (wCam - 120, 28),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (100, 255, 100), 2)

    cv2.imshow("Gesture Mouse", img)
    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
