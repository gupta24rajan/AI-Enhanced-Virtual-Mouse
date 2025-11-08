from dataclasses import dataclass

@dataclass
class AppConfig:
    ip_camera_url: str = "http://192.168.1.100:81/stream"
    max_hands: int = 2
    min_det_conf: float = 0.7
    min_track_conf: float = 0.5
    history_len: int = 10
    smoothing_default: int = 7
    click_thresh_default: int = 20
    hud: bool = True  # draw on-screen HUD
