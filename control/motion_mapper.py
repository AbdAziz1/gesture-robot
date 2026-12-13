
class MotionMapper:
    VALID_JOINTS = {"base", "shoulder", "elbow"}

    def __init__(self, deadzone=0.004):
        if deadzone <= 0 or deadzone >= 0.5:
            raise ValueError("Deadzone must be between 0 and 0.5.")

        self.deadzone = deadzone
        self.active_joint = None
        self.previous_x = None

    def update(self, joint, fingertip_x):
        if joint not in self.VALID_JOINTS:
            self.reset()
            return 0

        if fingertip_x is None or not 0.0 <= fingertip_x <= 1.0:
            self.reset()
            return 0

        # When changing joints, establish a fresh starting position.
        if joint != self.active_joint:
            self.active_joint = joint
            self.previous_x = fingertip_x
            return 0

        if self.previous_x is None:
            self.previous_x = fingertip_x
            return 0

        # Compare this frame with the previous frame.
        movement = fingertip_x - self.previous_x
        self.previous_x = fingertip_x

        if movement > self.deadzone:
            return 1       # Finger moved right: increase angle.

        if movement < -self.deadzone:
            return -1      # Finger moved left: decrease angle.

        return 0           # No meaningful movement.

    def reset(self):
        self.active_joint = None
        self.previous_x = None
