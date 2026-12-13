
import math

import mujoco

from robot.joint_manager import JointManager

from config.settings import (
    INITIAL_POSE,
    JOINT_STEP,
)


class RobotController:

    def __init__(self, model, data):

        self.model = model
        self.data = data

        self.joints = JointManager(model, data)

        # Maintain independent target positions.
        self.targets = INITIAL_POSE.copy()

        self.gripper_closed = False

        self.initialize_robot()

    # ----------------------------------
    # INITIALIZE ROBOT
    # ----------------------------------

    def initialize_robot(self):

        mujoco.mj_resetData(
            self.model,
            self.data
        )

        # Set initial joint positions.
        for name, angle in self.targets.items():

            joint_id = self.joints.joint_ids[name]

            address = self.model.jnt_qposadr[joint_id]

            self.data.qpos[address] = math.radians(angle)

            # Set actuator target.
            actuator_id = self.joints.actuator_ids[name]

            self.data.ctrl[actuator_id] = angle

        # Start with open gripper.
        self.gripper_closed = False

        self.joints.set_gripper(False)

        # Update derived simulation quantities.
        mujoco.mj_forward(
            self.model,
            self.data
        )

        print("Robot initialized.")
        self.joints.print_joint_positions()

    # ----------------------------------
    # MOVE ONE JOINT
    # ----------------------------------


    def move_joint(self, joint, direction, step=None):
        if joint not in self.targets:
            raise ValueError(f"Unknown joint: {joint}")

        if step is None:
            step = JOINT_STEP

        new_target = self.targets[joint] + direction * step

        applied_target = self.joints.set_joint_target(
            joint,
            new_target
        )

        self.targets[joint] = applied_target

        print(
            f"{joint.upper()} target: "
            f"{applied_target:.1f} degrees"
        )

    # ----------------------------------
    # GRIPPER
    # ----------------------------------

    def toggle_gripper(self):

        self.gripper_closed = not self.gripper_closed

        self.joints.set_gripper(
            self.gripper_closed
        )

        state = (
            "CLOSED"
            if self.gripper_closed
            else "OPEN"
        )

        print(f"Gripper: {state}")

    def open_gripper(self):

        self.gripper_closed = False

        self.joints.set_gripper(False)

        print("Gripper OPEN")

    def close_gripper(self):

        self.gripper_closed = True

        self.joints.set_gripper(True)

        print("Gripper CLOSED")

    # ----------------------------------
    # STATUS
    # ----------------------------------

    def show_status(self):

        print("\nTarget positions:")

        for name, angle in self.targets.items():

            print(
                f"{name:12s}: {angle:8.2f} degrees"
            )

        self.joints.print_joint_positions()
