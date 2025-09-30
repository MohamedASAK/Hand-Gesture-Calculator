import cv2
import mediapipe as mp
import numpy as np
import time

# Mediapipe hands
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1)

# Calculator buttons layout (added <-)
BUTTONS = [
    ["C"],
    ["7", "8", "9", "/"],
    ["4", "5", "6", "*"],
    ["1", "2", "3", "-"],
    ["0", "<-", "=", "+"]
]

# UI settings
BTN_W, BTN_H = 100, 80
START_X, START_Y = 50, 120
PADDING = 10

# Calculator state
expr = ""
result = None
last_clicked = None
last_click_time = 0
click_delay = 0.6  # seconds
click_highlight_time = 0.3  # seconds


# ---------------- Helper functions ----------------
def get_button_at(x, y):
    for r, row in enumerate(BUTTONS):
        for c, label in enumerate(row):
            bx = START_X + c * (BTN_W + PADDING)
            by = START_Y + r * (BTN_H + PADDING)
            if bx < x < bx + BTN_W and by < y < by + BTN_H:
                return label
    return None


def handle_click(label, expr, result):
    if label == "C":
        return "", None
    elif label == "<-":
        return expr[:-1], None
    elif label == "=":
        try:
            result = eval(expr)
        except:
            result = "Error"
        return expr, result
    else:
        return expr + label, result


def get_button_colors(label):
    """Special colors per button"""
    if label == "C":
        return (200, 80, 80)  # red
    elif label == "=":
        return (80, 200, 120)  # green
    elif label == "<-":
        return (180, 120, 200)  # purple
    elif label in {"+", "-", "*", "/"}:
        return (255, 200, 120)  # orange
    else:
        return (220, 220, 220)  # light gray


def draw_buttons(img, hover_btn=None, click_btn=None, click_time=0):
    for r, row in enumerate(BUTTONS):
        for c, label in enumerate(row):
            x = START_X + c * (BTN_W + PADDING)
            y = START_Y + r * (BTN_H + PADDING)

            base_color = get_button_colors(label)
            fill_color = base_color
            border_color = (60, 60, 60)
            text_color = (20, 20, 20)

            # hover effect (lighter)
            if hover_btn == label:
                fill_color = tuple(min(255, v + 30) for v in base_color)

            # click feedback (animation: darker + shrink)
            shrink = 0
            if click_btn == label and time.time() - click_time < click_highlight_time:
                fill_color = tuple(max(0, v - 40) for v in base_color)
                shrink = 6  # shrink size

            # draw rounded rectangle (simulate pressed button)
            cv2.rectangle(img,
                          (x + shrink, y + shrink),
                          (x + BTN_W - shrink, y + BTN_H - shrink),
                          fill_color, -1, cv2.LINE_AA)
            cv2.rectangle(img,
                          (x + shrink, y + shrink),
                          (x + BTN_W - shrink, y + BTN_H - shrink),
                          border_color, 2, cv2.LINE_AA)

            # draw text centered
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 1.2, 2)
            lx = x + (BTN_W - tw) // 2
            ly = y + (BTN_H + th) // 2
            cv2.putText(img, label, (lx, ly), cv2.FONT_HERSHEY_SIMPLEX, 1.2, text_color, 2)


def draw_display(img, expr, result=None):
    # main display box
    cv2.rectangle(img, (START_X, 20), (START_X + 4 * (BTN_W + PADDING) - PADDING, 100),
                  (245, 245, 245), -1, cv2.LINE_AA)
    cv2.rectangle(img, (START_X, 20), (START_X + 4 * (BTN_W + PADDING) - PADDING, 100),
                  (80, 80, 80), 2, cv2.LINE_AA)

    # expression (smaller font)
    cv2.putText(img, expr[-20:], (START_X + 10, 55), cv2.FONT_HERSHEY_SIMPLEX,
                1.0, (10, 10, 10), 2)

    # result (bigger bold font)
    if result is not None:
        cv2.putText(img, "= " + str(result), (START_X + 10, 90),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 100, 0), 3)


# ---------------- Main loop ----------------
cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    hover_btn = None

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            h, w, _ = frame.shape
            index_tip = np.array([
                int(hand_landmarks.landmark[8].x * w),
                int(hand_landmarks.landmark[8].y * h)
            ])
            thumb_tip = np.array([
                int(hand_landmarks.landmark[4].x * w),
                int(hand_landmarks.landmark[4].y * h)
            ])

            # hover highlight
            hover_btn = get_button_at(index_tip[0], index_tip[1])

            # draw fingertip
            cv2.circle(frame, tuple(index_tip), 10, (0, 0, 255), -1)

            # pinch detection
            dist = np.linalg.norm(index_tip - thumb_tip)
            if dist < 40:
                if time.time() - last_click_time > click_delay:
                    clicked_btn = get_button_at(index_tip[0], index_tip[1])
                    if clicked_btn:
                        expr, result = handle_click(clicked_btn, expr, result)
                        last_clicked = clicked_btn
                        last_click_time = time.time()

    # draw calculator UI
    draw_buttons(frame, hover_btn=hover_btn, click_btn=last_clicked, click_time=last_click_time)
    draw_display(frame, expr, result)

    cv2.imshow("Calculator - MediaPipe", frame)
    if cv2.waitKey(1) & 0xFF == 27:  # ESC to quit
        break

cap.release()
cv2.destroyAllWindows()