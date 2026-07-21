import cv2
import mediapipe as mp
import numpy as np
import os
import time
import threading
from datetime import datetime

# ============================================================
# Modified Peace Blur Detector
# Inspired by @aplinsurs TikTok & original @claramiadevira
# Features: V-sign blur with "Foto kita blur" text,
#           Fist → "Hidup Jokowi!!!" red overlay,
#           Thumbs up → Motion blur, Palm → Radial, OK → Frosted
#           + Background music
# ============================================================

# -- Setup MediaPipe Hands --
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.65,
    min_tracking_confidence=0.55
)

# -- Screenshot folder --
SCREENSHOT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots")
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

# -- Sound files --
SOUNDS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")
SOUND_PEACE = os.path.join(SOUNDS_DIR, "peace.mp3")
SOUND_JOKOWI = os.path.join(SOUNDS_DIR, "jokowi.mp3")

# -- Blur intensity (smooth transition) --
current_blur_strength = 0.0
TARGET_BLUR_STRENGTH = 1.0
BLUR_FADE_SPEED = 0.08


# ============================================================
# Dynamic Sound Manager (Pygame / Playsound)
# ============================================================

class SoundManager:
    def __init__(self):
        self.current_track = None
        self.pygame_ready = False
        try:
            import pygame
            pygame.mixer.init()
            self.pygame_ready = True
            print("  SoundManager: Initialized with pygame")
        except ImportError:
            print("  SoundManager: pygame not found, using basic sound")

    def play(self, track_name):
        if self.current_track == track_name:
            return
        self.current_track = track_name
        
        filepath = SOUND_PEACE if track_name == "peace" else (SOUND_JOKOWI if track_name == "jokowi" else None)
        if not filepath or not os.path.exists(filepath):
            return

        if self.pygame_ready:
            try:
                import pygame
                pygame.mixer.music.load(filepath)
                pygame.mixer.music.set_volume(0.7)
                pygame.mixer.music.play(-1)
            except Exception as e:
                print(f"  Error playing {track_name}: {e}")
        else:
            try:
                from playsound import playsound
                def loop_play():
                    try:
                        playsound(filepath)
                    except:
                        pass
                threading.Thread(target=loop_play, daemon=True).start()
            except:
                pass

    def stop(self):
        if not self.current_track:
            return
        self.current_track = None
        if self.pygame_ready:
            try:
                import pygame
                pygame.mixer.music.stop()
            except:
                pass

sound_manager = SoundManager()


# ============================================================
# Gesture Detection Functions
# ============================================================

def finger_up(tip, pip, landmarks):
    return landmarks[tip].y < landmarks[pip].y

def thumb_up_check(landmarks):
    return landmarks[4].y < landmarks[3].y and landmarks[4].y < landmarks[2].y

def is_peace(landmarks):
    """Peace/V-sign: index + middle up, ring + pinky down."""
    return (finger_up(8, 6, landmarks) and finger_up(12, 10, landmarks)
            and not finger_up(16, 14, landmarks) and not finger_up(20, 18, landmarks))

def is_thumbs_up(landmarks):
    """Thumbs up: thumb up, all others down."""
    return (thumb_up_check(landmarks) and not finger_up(8, 6, landmarks)
            and not finger_up(12, 10, landmarks) and not finger_up(16, 14, landmarks)
            and not finger_up(20, 18, landmarks))

def is_open_palm(landmarks):
    """Open palm: all five fingers up."""
    return (thumb_up_check(landmarks) and finger_up(8, 6, landmarks)
            and finger_up(12, 10, landmarks) and finger_up(16, 14, landmarks)
            and finger_up(20, 18, landmarks))

def is_fist(landmarks):
    """Fist / Merdeka: all 4 main fingers curled."""
    dist = lambda p1, p2: ((p1.x - p2.x) ** 2 + (p1.y - p2.y) ** 2) ** 0.5
    wrist = landmarks[0]
    if wrist.y > 0.86:
        return False
    idx_curled = not finger_up(8, 6, landmarks) or dist(landmarks[8], wrist) <= dist(landmarks[6], wrist) * 1.15
    mid_curled = not finger_up(12, 10, landmarks) or dist(landmarks[12], wrist) <= dist(landmarks[10], wrist) * 1.15
    rng_curled = not finger_up(16, 14, landmarks) or dist(landmarks[16], wrist) <= dist(landmarks[14], wrist) * 1.15
    pnk_curled = not finger_up(20, 18, landmarks) or dist(landmarks[20], wrist) <= dist(landmarks[18], wrist) * 1.15
    return idx_curled and mid_curled and rng_curled and pnk_curled and not is_peace(landmarks)

def is_ok_sign(landmarks):
    """OK sign: thumb + index touching, others up."""
    dist = ((landmarks[4].x - landmarks[8].x) ** 2 + (landmarks[4].y - landmarks[8].y) ** 2) ** 0.5
    return (dist < 0.06 and finger_up(12, 10, landmarks)
            and finger_up(16, 14, landmarks) and finger_up(20, 18, landmarks))

def detect_gesture(landmarks):
    if is_peace(landmarks):
        return ("V Sign", "peace", "gaussian")
    elif is_fist(landmarks):
        return ("Fist", "fist", "jokowi")
    return None


# ============================================================
# Blur Effect Functions
# ============================================================

def apply_gaussian_blur(frame, strength):
    ksize = int(31 * strength) * 2 + 1
    ksize = max(1, ksize)
    return cv2.GaussianBlur(frame, (ksize, ksize), 0)

def apply_motion_blur(frame, strength):
    size = int(30 * strength)
    if size < 1:
        return frame
    kernel = np.zeros((size, size))
    kernel[int((size - 1) / 2), :] = np.ones(size)
    kernel = kernel / size
    return cv2.filter2D(frame, -1, kernel)

def apply_radial_blur(frame, strength):
    if strength < 0.05:
        return frame
    h, w = frame.shape[:2]
    cx, cy = w // 2, h // 2
    num_steps = max(1, int(10 * strength))
    result = frame.astype(np.float64)
    for i in range(1, num_steps + 1):
        scale = 1.0 + (i * 0.01 * strength)
        M = cv2.getRotationMatrix2D((cx, cy), 0, scale)
        shifted = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
        result += shifted.astype(np.float64)
    return (result / (num_steps + 1)).astype(np.uint8)

def apply_pixelate(frame, strength):
    if strength < 0.05:
        return frame
    h, w = frame.shape[:2]
    px = max(2, int(20 * strength))
    small = cv2.resize(frame, (w // px, h // px), interpolation=cv2.INTER_LINEAR)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)

def apply_frosted_glass(frame, strength):
    if strength < 0.05:
        return frame
    h, w = frame.shape[:2]
    radius = max(1, int(8 * strength))
    dx = np.random.randint(-radius, radius + 1, (h, w)).astype(np.float32)
    dy = np.random.randint(-radius, radius + 1, (h, w)).astype(np.float32)
    map_x = np.clip(np.arange(w) + dx, 0, w - 1).astype(np.float32)
    map_y = np.clip((np.arange(h).reshape(-1, 1) + dy), 0, h - 1).astype(np.float32)
    result = cv2.remap(frame, map_x, map_y, cv2.INTER_LINEAR)
    ksize = int(5 * strength) * 2 + 1
    ksize = max(1, ksize)
    return cv2.GaussianBlur(result, (ksize, ksize), 0)

def apply_jokowi_effect(frame, strength):
    """Red overlay + text 'Hidup Jokowi!!!'"""
    # Bright red/coral wash matching TikTok video
    red_layer = np.full_like(frame, (50, 40, 255)) # BGR format
    blended = cv2.addWeighted(frame, 0.55, red_layer, 0.45, 0)
    frame = cv2.addWeighted(blended, strength, frame, 1.0 - strength, 0)
    return frame


EFFECT_MAP = {
    "gaussian": apply_gaussian_blur,
    "motion": apply_motion_blur,
    "radial": apply_radial_blur,
    "pixelate": apply_pixelate,
    "frosted": apply_frosted_glass,
    "jokowi": apply_jokowi_effect,
}


# ============================================================
# Text Drawing with Outline (like in the video)
# ============================================================

def draw_text_with_outline(frame, text, pos, scale=1.5, color=(255, 255, 255),
                           outline_color=(0, 0, 0), thickness=3, outline_thickness=6):
    """Draw text with outline for better visibility."""
    x, y = pos
    # Draw outline
    cv2.putText(frame, text, (x, y), cv2.FONT_HERSHEY_DUPLEX,
                scale, outline_color, outline_thickness, cv2.LINE_AA)
    # Draw main text
    cv2.putText(frame, text, (x, y), cv2.FONT_HERSHEY_DUPLEX,
                scale, color, thickness, cv2.LINE_AA)


# ============================================================
# HUD Drawing
# ============================================================

def draw_hud(frame, gesture_info, blur_strength, peace_time, screenshot_flash=0.0):
    h, w = frame.shape[:2]

    # -- Screenshot flash effect --
    if screenshot_flash > 0:
        flash_overlay = np.ones_like(frame) * 255
        frame = cv2.addWeighted(flash_overlay, screenshot_flash, frame, 1.0 - screenshot_flash, 0)

    # -- Top banner for active gesture --
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, 50), (20, 20, 20), -1)
    cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)

    if gesture_info:
        name, gesture_type, effect = gesture_info

        # Status text at top
        status_color = (0, 255, 100) if gesture_type != "fist" else (0, 100, 255)
        status_text = f"{name.upper()} DETECTED"
        cv2.putText(frame, status_text, (15, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, status_color, 2, cv2.LINE_AA)

        # -- Special text overlays based on gesture --
        if gesture_type == "peace":
            # "Foto kita" then "Foto kita blur" based on how long peace is held
            if peace_time < 1.5:
                draw_text_with_outline(frame, "Foto kita", (w // 2 - 150, h // 2 + 20),
                                       scale=1.8, color=(255, 255, 255))
            else:
                draw_text_with_outline(frame, "Foto kita blur", (w // 2 - 220, h // 2 + 20),
                                       scale=1.8, color=(255, 255, 255))

        elif gesture_type == "fist":
            # "HIDUP JOKOWI !!!" in white with red outline
            draw_text_with_outline(frame, "HIDUP JOKOWI !!!", (w // 2 - 250, h // 2 + 20),
                                   scale=2.0, color=(255, 255, 255),
                                   outline_color=(40, 0, 210), thickness=4, outline_thickness=9)

        elif gesture_type == "thumbsup":
            draw_text_with_outline(frame, "Mantap!", (w // 2 - 100, h // 2 + 20),
                                   scale=1.8, color=(0, 255, 200))

        elif gesture_type == "palm":
            draw_text_with_outline(frame, "Stop!", (w // 2 - 80, h // 2 + 20),
                                   scale=1.8, color=(255, 200, 0))

        elif gesture_type == "ok":
            draw_text_with_outline(frame, "Oke gas!", (w // 2 - 120, h // 2 + 20),
                                   scale=1.8, color=(200, 150, 255))
    else:
        cv2.putText(frame, "NORMAL MODE", (15, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (150, 150, 150), 2, cv2.LINE_AA)

    # -- Bottom controls --
    bottom_overlay = frame.copy()
    cv2.rectangle(bottom_overlay, (0, h - 35), (w, h), (20, 20, 20), -1)
    cv2.addWeighted(bottom_overlay, 0.6, frame, 0.4, 0, frame)

    controls = "Q / ESC: Keluar"
    cv2.putText(frame, controls, (w - 200, h - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (150, 150, 150), 1)

    # -- Screenshot flash --
    if screenshot_flash > 0:
        flash = np.ones_like(frame, dtype=np.uint8) * 255
        cv2.addWeighted(flash, min(screenshot_flash, 1.0) * 0.5, frame, 1.0, 0, frame)
        cv2.putText(frame, "SCREENSHOT SAVED!", (w // 2 - 150, h // 2 - 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 120), 3, cv2.LINE_AA)

    return frame


# ============================================================
# Main Loop
# ============================================================

def main():
    global current_blur_strength

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam!")
        return

    print("=" * 50)
    print("  AI HAND GESTURE & AUDIO STUDIO")
    print("  Developer: Faqih Sofyan (@faqihsofyan12-ui)")
    print("=" * 50)
    print("  Gestures (1 Hand Mode):")
    print("    V Sign -> Blur + 'Foto kita blur'")
    print("    Fist   -> Red Glow + 'Salam Merdeka!!!'")
    print("-" * 50)
    print("  Controls:")
    print("    [S]   Save screenshot")
    print("    [H]   Toggle hand skeleton")
    print("    [Q/ESC] Quit")
    print("=" * 50)

    show_skeleton = True
    screenshot_flash = 0.0
    current_effect = None
    peace_start_time = None
    peace_duration = 0.0

    while True:
        success, frame = cap.read()
        if not success:
            break

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        hand_result = hands.process(rgb)

        gesture_info = None

        if hand_result.multi_hand_landmarks:
            # Sort hands by middle knuckle height ascending (highest hand on screen evaluated first)
            sorted_hands = sorted(hand_result.multi_hand_landmarks, key=lambda h: h.landmark[9].y)
            for hand_landmarks in sorted_hands[:1]: # only process the top 1 active hand
                if show_skeleton:
                    mp_drawing.draw_landmarks(
                        frame, hand_landmarks, mp_hands.HAND_CONNECTIONS,
                        mp_drawing.DrawingSpec(color=(180, 130, 255), thickness=2, circle_radius=3),
                        mp_drawing.DrawingSpec(color=(100, 255, 180), thickness=2)
                    )
                detected = detect_gesture(hand_landmarks.landmark)
                if detected:
                    gesture_info = detected
                    break

        # Dynamic Sound triggering
        if gesture_info and gesture_info[1] in ["peace", "fist"]:
            sound_manager.play("peace" if gesture_info[1] == "peace" else "jokowi")
        else:
            sound_manager.stop()

        # Track peace sign duration (for text transition)
        if gesture_info and gesture_info[1] == "peace":
            if peace_start_time is None:
                peace_start_time = time.time()
            peace_duration = time.time() - peace_start_time
        else:
            peace_start_time = None
            peace_duration = 0.0

        # -- Smooth blur transition --
        if gesture_info:
            current_effect = gesture_info[2]
            current_blur_strength += BLUR_FADE_SPEED
            if current_blur_strength > TARGET_BLUR_STRENGTH:
                current_blur_strength = TARGET_BLUR_STRENGTH
        else:
            current_blur_strength -= BLUR_FADE_SPEED
            if current_blur_strength < 0:
                current_blur_strength = 0
                current_effect = None

        # -- Apply effect --
        if current_effect and current_blur_strength > 0:
            effect_fn = EFFECT_MAP.get(current_effect)
            if effect_fn:
                frame = effect_fn(frame, current_blur_strength)

        # -- Draw HUD --
        frame = draw_hud(frame, gesture_info, current_blur_strength, peace_duration, screenshot_flash)

        if screenshot_flash > 0:
            screenshot_flash -= 0.1

        cv2.imshow("Peace Blur Detector - Enhanced", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == 27 or key == ord('q') or key == ord('Q'):
            break
        elif key == ord('s') or key == ord('S'):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = os.path.join(SCREENSHOT_DIR, f"screenshot_{timestamp}.png")
            cv2.imwrite(filepath, frame)
            print(f"  Screenshot saved: {filepath}")
            screenshot_flash = 1.0
        elif key == ord('h') or key == ord('H'):
            show_skeleton = not show_skeleton
            print(f"  Hand skeleton: {'ON' if show_skeleton else 'OFF'}")

    cap.release()
    cv2.destroyAllWindows()
    sound_manager.stop()

    print("\nBye!")


if __name__ == "__main__":
    main()
