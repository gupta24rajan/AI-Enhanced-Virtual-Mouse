import pyautogui
from .utilities import log_action

def process_voice_command(command, log_buffer):
    c = command.lower()

    if "scroll down" in c:
        pyautogui.scroll(-300)
        log_action(log_buffer, "Voice Scroll Down")

    elif "scroll up" in c:
        pyautogui.scroll(300)
        log_action(log_buffer, "Voice Scroll Up")

    elif "open browser" in c:
        # leave as a hook; launching apps is platform-specific
        log_action(log_buffer, "Voice Open Browser")

    elif "next tab" in c:
        pyautogui.hotkey("ctrl", "tab")
        log_action(log_buffer, "Voice Next Tab")

    elif "previous tab" in c or "prev tab" in c:
        pyautogui.hotkey("ctrl", "shift", "tab")
        log_action(log_buffer, "Voice Prev Tab")

    else:
        log_action(log_buffer, f"Unrecognized Voice: {command}")
