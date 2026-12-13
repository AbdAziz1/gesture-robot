
import math


class GestureDetector:

    def __init__(
        self,
        pinch_close_threshold=0.30,
        pinch_open_threshold=0.45
    ):

        self.pinch_close_threshold = (
            pinch_close_threshold
        )

        self.pinch_open_threshold = (
            pinch_open_threshold
        )

        # Store pinch state independently for each hand.
        self.pinch_states = {
            "Left": False,
            "Right": False
        }

    # ----------------------------------
    # DISTANCE CALCULATION
    # ----------------------------------

    @staticmethod
    def distance(point_a, point_b):

        return math.sqrt(
            (point_a[0] - point_b[0]) ** 2
            + (point_a[1] - point_b[1]) ** 2
        )

    # ----------------------------------
    # FINGER DETECTION
    # ----------------------------------

    @staticmethod
    def is_finger_extended(landmarks, tip, pip, mcp):

        tip_y = landmarks[tip][1]
        pip_y = landmarks[pip][1]
        mcp_y = landmarks[mcp][1]

        # Assumes an approximately upright hand.
        return (
            tip_y < pip_y
            and tip_y < mcp_y
        )

    def detect_fingers(self, landmarks):

        fingers = {
            "index": self.is_finger_extended(
                landmarks, 8, 6, 5
            ),

            "middle": self.is_finger_extended(
                landmarks, 12, 10, 9
            ),

            "ring": self.is_finger_extended(
                landmarks, 16, 14, 13
            ),

            "pinky": self.is_finger_extended(
                landmarks, 20, 18, 17
            )
        }

        return fingers

    # ----------------------------------
    # RIGHT HAND ARM GESTURES
    # ----------------------------------

    @staticmethod
    def detect_arm_gesture(fingers):

        index = fingers["index"]
        middle = fingers["middle"]
        ring = fingers["ring"]
        pinky = fingers["pinky"]

        if index and not middle and not ring and not pinky:
            return "base"

        if index and middle and not ring and not pinky:
            return "shoulder"

        if index and middle and ring and not pinky:
            return "elbow"

        return None

    # ----------------------------------
    # LEFT HAND PINCH DETECTION
    # ----------------------------------

    def detect_pinch(self, landmarks, hand_label):

        thumb_tip = landmarks[4]
        index_tip = landmarks[8]

        wrist = landmarks[0]
        middle_mcp = landmarks[9]

        # Distance between thumb and index finger.
        pinch_distance = self.distance(
            thumb_tip,
            index_tip
        )

        # Normalize against palm size.
        palm_size = self.distance(
            wrist,
            middle_mcp
        )

        if palm_size < 1e-6:
            return False, 0.0

        normalized_distance = (
            pinch_distance / palm_size
        )

        previous_state = self.pinch_states[hand_label]

        # Hysteresis prevents rapid switching.
        if not previous_state:

            if normalized_distance < self.pinch_close_threshold:
                previous_state = True

        else:

            if normalized_distance > self.pinch_open_threshold:
                previous_state = False

        self.pinch_states[hand_label] = previous_state

        return previous_state, normalized_distance

    # ----------------------------------
    # PROCESS ALL DETECTED HANDS
    # ----------------------------------

    def process(self, detected_hands):

        gesture_results = []

        for hand in detected_hands:

            label = hand["label"]
            landmarks = hand["landmarks"]

            fingers = self.detect_fingers(
                landmarks
            )

            arm_gesture = None
            pinch = False
            pinch_distance = None

            if label == "Right":

                arm_gesture = self.detect_arm_gesture(
                    fingers
                )

            elif label == "Left":

                pinch, pinch_distance = self.detect_pinch(
                    landmarks,
                    label
                )

            gesture_results.append({
                "label": label,
                "confidence": hand["confidence"],
                "fingers": fingers,
                "arm_gesture": arm_gesture,
                "pinch": pinch,
                "pinch_distance": pinch_distance
            })

        return gesture_results
