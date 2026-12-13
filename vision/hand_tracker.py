
import cv2
import mediapipe as mp


class HandTracker:

    def __init__(
        self,
        max_hands=2,
        detection_confidence=0.6,
        tracking_confidence=0.6
    ):

        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils

        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            model_complexity=0,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence
        )

        print("MediaPipe HandTracker initialized.")

    def process(self, frame):

        # OpenCV uses BGR.
        # MediaPipe expects RGB.
        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        results = self.hands.process(rgb_frame)

        detected_hands = []

        if results.multi_hand_landmarks:

            for hand_landmarks, handedness in zip(
                results.multi_hand_landmarks,
                results.multi_handedness
            ):

                # Identify physical hand.
                hand_label = (
                    handedness.classification[0].label
                )

                confidence = (
                    handedness.classification[0].score
                )

                # Extract normalized landmark coordinates.
                landmarks = []

                for landmark in hand_landmarks.landmark:

                    landmarks.append((
                        landmark.x,
                        landmark.y,
                        landmark.z
                    ))

                hand_data = {
                    "label": hand_label,
                    "confidence": confidence,
                    "landmarks": landmarks
                }

                detected_hands.append(hand_data)

                # Draw skeleton on camera frame.
                self.mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS
                )

                # Display hand identification.
                wrist = hand_landmarks.landmark[0]

                height, width, _ = frame.shape

                x = int(wrist.x * width)
                y = int(wrist.y * height)

                cv2.putText(
                    frame,
                    f"{hand_label} ({confidence:.2f})",
                    (x, y - 20),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

        return detected_hands, frame

    def close(self):

        self.hands.close()

        print("HandTracker closed.")
