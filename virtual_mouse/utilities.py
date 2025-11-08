import time
import numpy as np
import cv2
import pyautogui

def timestamp() -> str:
    return time.strftime("%H:%M:%S")

def log_action(buffer, action, hand=""):
    msg = f"[{timestamp()}] {hand} : {action}" if hand else f"[{timestamp()}] {action}"
    buffer.append(msg)
    print(msg)

def extract_landmarks(hand_landmarks, w, h):
    # returns list of tuples (idx, x, y)
    return [(i, int(p.x * w), int(p.y * h)) for i, p in enumerate(hand_landmarks.landmark)]

def map_to_screen(index_tip, frame_w, frame_h):
    screen_w, screen_h = pyautogui.size()  # query at runtime
    x = np.interp(index_tip[1], (frame_w * 0.1, frame_w * 0.9), (0, screen_w))
    y = np.interp(index_tip[2], (frame_h * 0.1, frame_h * 0.9), (0, screen_h))
    return x, y

def draw_hud(frame, text_lines, org=(10, 18)):
    y = org[1]
    for line in text_lines:
        cv2.putText(frame, line, (org[0], y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1, cv2.LINE_AA)
        y += 18
    return frame
