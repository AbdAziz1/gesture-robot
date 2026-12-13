
from control.motion_mapper import MotionMapper


def test_initial_calibration():

    mapper = MotionMapper(deadzone=0.06)

    direction = mapper.update("base", 0.50)

    assert direction == 0


def test_positive_movement():

    mapper = MotionMapper(deadzone=0.06)

    mapper.update("base", 0.50)

    assert mapper.update("base", 0.60) == 1


def test_negative_movement():

    mapper = MotionMapper(deadzone=0.06)

    mapper.update("base", 0.50)

    assert mapper.update("base", 0.40) == -1


def test_deadzone():

    mapper = MotionMapper(deadzone=0.06)

    mapper.update("base", 0.50)

    assert mapper.update("base", 0.53) == 0


def test_joint_recalibration():

    mapper = MotionMapper(deadzone=0.06)

    mapper.update("base", 0.50)

    # Changing joint establishes a new reference.
    assert mapper.update("shoulder", 0.80) == 0

    # New reference is 0.80.
    assert mapper.update("shoulder", 0.90) == 1


def test_invalid_joint():

    mapper = MotionMapper()

    assert mapper.update("wrist", 0.50) == 0


if __name__ == "__main__":

    test_initial_calibration()
    test_positive_movement()
    test_negative_movement()
    test_deadzone()
    test_joint_recalibration()
    test_invalid_joint()

    print("All motion mapper tests passed!")
