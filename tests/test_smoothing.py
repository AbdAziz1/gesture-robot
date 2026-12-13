
from control.gesture_mapper import GestureCommand
from control.smoothing import GestureSmoother


def test_arm_stabilization():

    smoother = GestureSmoother(arm_frames=5)

    command = GestureCommand(
        active_joint="base"
    )

    # First four frames must not activate the joint.
    for _ in range(4):

        result = smoother.update(command)

        assert result.active_joint is None

    # Fifth frame confirms the gesture.
    result = smoother.update(command)

    assert result.active_joint == "base"


def test_gripper_stabilization():

    smoother = GestureSmoother(gripper_frames=3)

    command = GestureCommand(
        gripper_closed=True
    )

    for _ in range(2):

        result = smoother.update(command)

        assert result.gripper_closed is None

    result = smoother.update(command)

    assert result.gripper_closed is True


def test_missing_left_hand_preserves_gripper():

    smoother = GestureSmoother(gripper_frames=3)

    pinch = GestureCommand(gripper_closed=True)

    for _ in range(3):
        smoother.update(pinch)

    missing_hand = GestureCommand(
        active_joint=None,
        gripper_closed=None
    )

    result = smoother.update(missing_hand)

    assert result.gripper_closed is True


def test_arm_gesture_release():

    smoother = GestureSmoother(arm_frames=2)

    base = GestureCommand(active_joint="base")

    smoother.update(base)
    smoother.update(base)

    assert smoother.stable_joint == "base"

    neutral = GestureCommand()

    smoother.update(neutral)
    result = smoother.update(neutral)

    assert result.active_joint is None


if __name__ == "__main__":

    test_arm_stabilization()
    test_gripper_stabilization()
    test_missing_left_hand_preserves_gripper()
    test_arm_gesture_release()

    print("All smoothing tests passed!")
