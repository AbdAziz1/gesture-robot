
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class GestureCommand:
    """
    Represents the robot command generated
    from the detected hand gestures.
    """

    active_joint: Optional[str] = None
    gripper_closed: Optional[bool] = None


class GestureMapper:
    """
    Converts GestureDetector output into
    independent robot control commands.
    """

    VALID_JOINTS = {
        "base",
        "shoulder",
        "elbow"
    }

    def __init__(self, minimum_confidence=0.6):
        self.minimum_confidence = minimum_confidence

    def map_gestures(self, gesture_results):

        right_hand = None
        left_hand = None

        # Separate the two hands.
        for hand in gesture_results:

            label = hand["label"]

            if label == "Right":
                right_hand = hand

            elif label == "Left":
                left_hand = hand

        # ----------------------------------
        # RIGHT HAND: ARM JOINT SELECTION
        # ----------------------------------

        active_joint = None

        if (
            right_hand is not None
            and right_hand.get(
                "confidence", 1.0
            ) >= self.minimum_confidence
        ):

            detected_joint = right_hand.get(
                "arm_gesture"
            )

            if detected_joint in self.VALID_JOINTS:
                active_joint = detected_joint

        # ----------------------------------
        # LEFT HAND: GRIPPER CONTROL
        # ----------------------------------

        gripper_closed = None

        if (
            left_hand is not None
            and left_hand.get(
                "confidence", 1.0
            ) >= self.minimum_confidence
        ):

            # Pinch = close.
            # No pinch = open.
            gripper_closed = bool(
                left_hand.get("pinch", False)
            )

        # ----------------------------------
        # RETURN ROBOT COMMAND
        # ----------------------------------

        return GestureCommand(
            active_joint=active_joint,
            gripper_closed=gripper_closed
        )
