import math
from .sensitivity import check_click_stability

# Simple geometric rule-based gestures using landmark indices
TIP = [4, 8, 12, 16, 20]
PIP = [3, 6, 10, 14, 18]

def _is_finger_up(lm, tip_idx, pip_idx, palm_y):
    tip_y = lm[tip_idx][2]
    pip_y = lm[pip_idx][2]
    return tip_y < min(pip_y, palm_y)  # above palm

def predict_gesture(landmarks, click_threshold, index_history):
    # Needed points
    palm = landmarks[0]
    index_tip = landmarks[8]
    middle_tip = landmarks[12]
    index_pip = landmarks[6]
    middle_pip = landmarks[10]
    thumb_tip = landmarks[4]

    palm_y = palm[2]
    idx_up = _is_finger_up(landmarks, 8, 6, palm_y)
    mid_up = _is_finger_up(landmarks, 12, 10, palm_y)
    thr_up = _is_finger_up(landmarks, 16, 14, palm_y)
    pin_up = _is_finger_up(landmarks, 20, 18, palm_y)

    # Movement: index only up
    if idx_up and not mid_up and not thr_up and not pin_up:
        index_history.append(index_tip[1:3])
        return "Movement", 0.9

    # LeftClick: index + thumb pinch
    pinch_dist = math.hypot(index_tip[1]-thumb_tip[1], index_tip[2]-thumb_tip[2])
    if pinch_dist < click_threshold and check_click_stability(index_history):
        return "LeftClick", 0.85

    # RightClick: index+middle close together
    idx_mid_dist = math.hypot(index_tip[1]-middle_tip[1], index_tip[2]-middle_tip[2])
    if idx_mid_dist < click_threshold and check_click_stability(index_history):
        return "RightClick", 0.8

    # Scroll: middle up (wheel gesture)
    if mid_up and not idx_up:
        return "Scroll", 0.75

    # PinchZoom: both index & thumb up and moving apart (detected at core if both hands pinch)
    if idx_up:
        return "PinchZoom", 0.6

    return "None", 0.3
