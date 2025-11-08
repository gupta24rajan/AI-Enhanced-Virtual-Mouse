import cv2
import mediapipe as mp
import numpy as np
import pyautogui
from collections import deque

from .gestures import predict_gesture
from .sensitivity import adaptive_sensitivity
from .voice import process_voice_command
from .utilities import extract_landmarks, log_action, map_to_screen, draw_hud
from .config import AppConfig

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils


class VirtualMouse:
    """
    Hand-gesture powered virtual mouse with optional ESP32-CAM input,
    adaptive sensitivity, click stability, and on-screen HUD.
    """

    def __init__(self, use_ip_cam: bool = False, config: AppConfig | None = None):
        self.cfg = config or AppConfig()
        self.use_ip_cam = use_ip_cam

        self.prev_x = 0.0
        self.prev_y = 0.0
        self.smoothing_factor = self.cfg.smoothing_default
        self.click_threshold = self.cfg.click_thresh_default
        self.index_history = deque(maxlen=self.cfg.history_len)
        self.log_buffer = deque(maxlen=15)

        self.hands = mp_hands.Hands(
            max_num_hands=self.cfg.max_hands,
            min_detection_confidence=self.cfg.min_det_conf,
            min_tracking_confidence=self.cfg.min_track_conf,
        )

        # PyAutoGUI safety (disable screen-corner fail-safe for big moves)
        pyautogui.FAILSAFE = False

        self._init_camera()

    def _init_camera(self):
        src = self.cfg.ip_camera_url if self.use_ip_cam else 0
        self.cap = cv2.VideoCapture(src)
        self.W, self.H = 640, 480
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.W)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.H)

    def run(self):
        print("AI Virtual Mouse System Running…  Press 'q' to quit.")
        while self.cap.isOpened():
            ok, frame = self.cap.read()
            if not ok:
                continue

            frame = cv2.flip(frame, 1)
            frame = self._process_frame(frame)

            cv2.imshow("AI Virtual Mouse", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        self.cap.release()
        cv2.destroyAllWindows()

    def _process_frame(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb)
        frame_h, frame_w, _ = frame.shape

        hands_data = []
        if results.multi_hand_landmarks:
            for hand_id, lm in enumerate(results.multi_hand_landmarks):
                # Draw
                mp_drawing.draw_landmarks(frame, lm, mp_hands.HAND_CONNECTIONS)

                landmarks = extract_landmarks(lm, frame_w, frame_h)
                gesture, conf = predict_gesture(landmarks, self.click_threshold, self.index_history)

                handedness = None
                if results.multi_handedness and len(results.multi_handedness) > hand_id:
                    handedness = results.multi_handedness[hand_id].classification[0].label

                hands_data.append({
                    'id': hand_id,
                    'handedness': handedness or "Unknown",
                    'gesture': gesture,
                    'landmarks': landmarks,
                    'confidence': conf
                })

        if len(hands_data) == 1:
            self._handle_single_hand(hands_data[0], frame_w, frame_h)
        elif len(hands_data) >= 2:
            self._handle_multi_hand(hands_data[:2])  # first two

        if self.cfg.hud:
            hud_lines = list(self.log_buffer)[-6:]
            frame = draw_hud(frame, hud_lines)

        return frame

    def _handle_single_hand(self, hand, frame_w, frame_h):
        gesture = hand['gesture']
        lm = hand['landmarks']
        index_tip = lm[8]

        self.smoothing_factor, self.click_threshold = adaptive_sensitivity(
            index_tip, self.prev_x, self.prev_y
        )

        screen_x, screen_y = map_to_screen(index_tip, frame_w, frame_h)
        smooth_x = self.prev_x + (screen_x - self.prev_x) / self.smoothing_factor
        smooth_y = self.prev_y + (screen_y - self.prev_y) / self.smoothing_factor

        if gesture == "Movement":
            pyautogui.moveTo(smooth_x, smooth_y)
            log_action(self.log_buffer, "Cursor Move", hand['handedness'])

        elif gesture == "LeftClick":
            pyautogui.click()
            log_action(self.log_buffer, "Left Click", hand['handedness'])

        elif gesture == "RightClick":
            pyautogui.rightClick()
            log_action(self.log_buffer, "Right Click", hand['handedness'])

        elif gesture == "Scroll":
            # vertical scroll based on middle finger position vs wrist
            if lm[12][2] < lm[0][2] - 40:
                pyautogui.scroll(60)
            else:
                pyautogui.scroll(-60)
            log_action(self.log_buffer, "Scroll", hand['handedness'])

        elif gesture == "PinchZoom":
            # handled better with two hands; here just log
            log_action(self.log_buffer, "Pinch Zoom (single)", hand['handedness'])

        self.prev_x, self.prev_y = smooth_x, smooth_y

    def _handle_multi_hand(self, hands):
        tip1 = hands[0]['landmarks'][8]
        tip2 = hands[1]['landmarks'][8]

        # Horizontal separation gesture: nav
        if abs(tip1[1] - tip2[1]) > 300:
            if tip1[1] > tip2[1]:
                pyautogui.hotkey('alt', 'right')
                log_action(self.log_buffer, "Next Page", "Both")
            else:
                pyautogui.hotkey('alt', 'left')
                log_action(self.log_buffer, "Previous Page", "Both")

        # Dual pinch implies zoom (left=zoom out, right=zoom in) – simplistic heuristic
        # You can expand with actual distance delta tracking for smooth zooming.
        # Here we just log for clarity.
        log_action(self.log_buffer, "Dual-Hand Mode", "Both")
