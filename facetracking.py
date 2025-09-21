import cv2
import mediapipe as mp
import serial
import time

# Adjust COM port to match Arduino IDE (Tools -> Port)
arduino = serial.Serial('COM6', 9600, timeout=1)
time.sleep(2)  # wait for Arduino to reset

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Convert to RGB for MediaPipe
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        for hand in result.multi_hand_landmarks:
            h, w, c = frame.shape

            # Index fingertip landmark = 8
            x = int(hand.landmark[8].x * w)
            y = int(hand.landmark[8].y * h)

            # Convert to servo angles
            servo_x = int((x / w) * 180)
            servo_y = int((y / h) * 180)

            # Send command to Arduino
            command = f"{servo_x},{servo_y}\n"
            arduino.write(command.encode())

            # Draw hand + fingertip
            mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)
            cv2.circle(frame, (x, y), 10, (0, 255, 0), -1)

    cv2.imshow("Finger Tracking", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
arduino.close()
cv2.destroyAllWindows()
