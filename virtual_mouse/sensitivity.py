import time, math

SMOOTH_DEFAULT = 7
CLICK_DEFAULT = 20
_last_time = time.time()

def adaptive_sensitivity(index_tip, prev_x, prev_y):
    """Adapt smoothing & click threshold based on motion speed."""
    global _last_time
    x, y = index_tip[1], index_tip[2]
    distance = math.hypot(x - prev_x, y - prev_y)
    dt = time.time() - _last_time
    speed = distance / (dt + 1e-6)
    _last_time = time.time()

    if speed > 250:
        return max(3, SMOOTH_DEFAULT - 3), CLICK_DEFAULT + 5
    elif speed < 50:
        return SMOOTH_DEFAULT + 3, max(8, CLICK_DEFAULT - 5)
    else:
        return SMOOTH_DEFAULT, CLICK_DEFAULT

def check_click_stability(history, pos_var_threshold=15):
    if len(history) < history.maxlen:
        return True
    import numpy as np
    arr = np.array(history)
    return (arr[:,0].var() < pos_var_threshold) and (arr[:,1].var() < pos_var_threshold)
