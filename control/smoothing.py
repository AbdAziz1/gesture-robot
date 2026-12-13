
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class StableGesture:
    active_joint: Optional[str] = None
    gripper_closed: Optional[bool] = None


class GestureSmoother:

    def __init__(
        self,
        arm_frames=5,
        gripper_frames=3
    ):

        self.arm_frames = arm_frames
        self.gripper_frames = gripper_frames

        # Arm gesture stabilization.
        self.arm_candidate = None
        self.arm_count = 0
        self.stable_joint = None

        # Gripper stabilization.
        self.gripper_candidate = None
        self.gripper_count = 0
        self.stable_gripper = None

    def update(self, command):

        # ----------------------------------
        # ARM GESTURE STABILIZATION
        # ----------------------------------

        incoming_joint = command.active_joint

        if incoming_joint == self.arm_candidate:

            self.arm_count += 1

        else:

            self.arm_candidate = incoming_joint
            self.arm_count = 1

        if self.arm_count >= self.arm_frames:

            self.stable_joint = self.arm_candidate

        # ----------------------------------
        # GRIPPER STABILIZATION
        # ----------------------------------

        incoming_gripper = command.gripper_closed

        # None means the left hand is unavailable.
        # Preserve the previous gripper state.
        if incoming_gripper is not None:

            if incoming_gripper == self.gripper_candidate:

                self.gripper_count += 1

            else:

                self.gripper_candidate = incoming_gripper
                self.gripper_count = 1

            if self.gripper_count >= self.gripper_frames:

                self.stable_gripper = self.gripper_candidate

        # ----------------------------------
        # RETURN STABILIZED COMMAND
        # ----------------------------------

        return StableGesture(
            active_joint=self.stable_joint,
            gripper_closed=self.stable_gripper
        )

    def reset(self):

        self.arm_candidate = None
        self.arm_count = 0
        self.stable_joint = None

        self.gripper_candidate = None
        self.gripper_count = 0
        self.stable_gripper = None


class WristSmoother:
    """
    Smooths MediaPipe wrist coordinates using EMA.
    Rejects unusually large coordinate jumps.
    """

    def __init__(
        self,
        alpha=0.25,
        max_jump=0.25
    ):

        if not 0 < alpha <= 1:
            raise ValueError("Alpha must be between 0 and 1.")

        if max_jump <= 0:
            raise ValueError("max_jump must be positive.")

        self.alpha = alpha
        self.max_jump = max_jump

        self.previous = None

    def update(self, wrist_x):

        if wrist_x is None:
            return None

        if not 0.0 <= wrist_x <= 1.0:
            return None

        # First measurement initializes the filter.
        if self.previous is None:

            self.previous = wrist_x

            return wrist_x

        # Reject sudden tracking jumps.
        if abs(wrist_x - self.previous) > self.max_jump:

            return self.previous

        # Exponential moving average.
        smoothed = (
            self.alpha * wrist_x
            + (1 - self.alpha) * self.previous
        )

        self.previous = smoothed

        return smoothed

    def reset(self):

        self.previous = None

