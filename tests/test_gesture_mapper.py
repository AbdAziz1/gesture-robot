
from control.gesture_mapper import GestureMapper


mapper = GestureMapper()


# Test 1: Right index finger only.
gestures = [
    {
        "label": "Right",
        "confidence": 0.95,
        "arm_gesture": "base",
        "pinch": False
    }
]

command = mapper.map_gestures(gestures)

assert command.active_joint == "base"
assert command.gripper_closed is None


# Test 2: Right index + middle.
gestures = [
    {
        "label": "Right",
        "confidence": 0.95,
        "arm_gesture": "shoulder",
        "pinch": False
    }
]

command = mapper.map_gestures(gestures)

assert command.active_joint == "shoulder"


# Test 3: Right index + middle + ring.
gestures = [
    {
        "label": "Right",
        "confidence": 0.95,
        "arm_gesture": "elbow",
        "pinch": False
    }
]

command = mapper.map_gestures(gestures)

assert command.active_joint == "elbow"


# Test 4: Left-hand pinch.
gestures = [
    {
        "label": "Left",
        "confidence": 0.95,
        "pinch": True
    }
]

command = mapper.map_gestures(gestures)

assert command.gripper_closed is True
assert command.active_joint is None


# Test 5: Left-hand pinch released.
gestures = [
    {
        "label": "Left",
        "confidence": 0.95,
        "pinch": False
    }
]

command = mapper.map_gestures(gestures)

assert command.gripper_closed is False


print("All gesture mapper tests passed!")
