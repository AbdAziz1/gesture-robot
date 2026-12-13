
# Original robot joint names
ARM_JOINTS = {
    "base": "J1_base",
    "shoulder": "J2_shoulder",
    "elbow": "J3_elbow",
}

# Original actuator names
ARM_ACTUATORS = {
    "base": "J1_base_deg",
    "shoulder": "J2_shoulder_deg",
    "elbow": "J3_elbow_deg",
}

GRIPPER_ACTUATOR = "gripper_m"

# Original robot joint limits (degrees)
JOINT_LIMITS = {
    "base": (-135.0, 135.0),
    "shoulder": (0.0, 180.0),
    "elbow": (-110.0, 110.0),
}

# Original gripper positions (metres)
GRIPPER_OPEN = 0.0
GRIPPER_CLOSED = 0.028

# Keyboard control increment
JOINT_STEP = 5.0

# Initial robot pose (degrees)
INITIAL_POSE = {
    "base": 0.0,
    "shoulder": 45.0,
    "elbow": -60.0,
}

# Simulation settings
SIMULATION_SUBSTEPS = 8

# ----------------------------------
# GESTURE CONTROL SETTINGS
# ----------------------------------

CAMERA_INDEX = 0

# Gesture stabilization
ARM_CONFIRMATION_FRAMES = 5
GRIPPER_CONFIRMATION_FRAMES = 3

# Repeat joint movement every 250 milliseconds.
GESTURE_JOINT_REPEAT_INTERVAL = 0.25

# MediaPipe confidence
HAND_DETECTION_CONFIDENCE = 0.6
HAND_TRACKING_CONFIDENCE = 0.6
GESTURE_MINIMUM_CONFIDENCE = 0.6

# ----------------------------------
# BIDIRECTIONAL GESTURE CONTROL
# ----------------------------------

# Wrist displacement required to trigger movement.
HAND_DEADZONE = 0.004

# Movement increment per command.
GESTURE_JOINT_STEP = 2.0

# Repeat interval in seconds.
GESTURE_REPEAT_INTERVAL = 0.12

# Smooth wrist movement.
WRIST_SMOOTHING_ALPHA = 0.25

# Maximum allowed hand-coordinate jump between frames.
MAX_WRIST_JUMP = 0.25