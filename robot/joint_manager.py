
import math
import mujoco

from config.settings import (
    ARM_JOINTS,
    ARM_ACTUATORS,
    GRIPPER_ACTUATOR,
    JOINT_LIMITS,
    GRIPPER_OPEN,
    GRIPPER_CLOSED,
)


class JointManager:

    def __init__(self, model, data):

        self.model = model
        self.data = data

        # Store joint IDs and qpos addresses.
        self.joint_ids = {}
        self.qpos_addresses = {}

        # Store actuator IDs.
        self.actuator_ids = {}

        self._initialize_ids()

    def _initialize_ids(self):

        # Find arm joints.
        for key, name in ARM_JOINTS.items():

            joint_id = mujoco.mj_name2id(
                self.model,
                mujoco.mjtObj.mjOBJ_JOINT,
                name
            )

            if joint_id < 0:
                raise ValueError(
                    f"Joint not found: {name}"
                )

            self.joint_ids[key] = joint_id

            self.qpos_addresses[key] = (
                self.model.jnt_qposadr[joint_id]
            )

        # Find arm actuators.
        for key, name in ARM_ACTUATORS.items():

            actuator_id = mujoco.mj_name2id(
                self.model,
                mujoco.mjtObj.mjOBJ_ACTUATOR,
                name
            )

            if actuator_id < 0:
                raise ValueError(
                    f"Actuator not found: {name}"
                )

            self.actuator_ids[key] = actuator_id

        # Find gripper actuator.
        self.gripper_id = mujoco.mj_name2id(
            self.model,
            mujoco.mjtObj.mjOBJ_ACTUATOR,
            GRIPPER_ACTUATOR
        )

        if self.gripper_id < 0:
            raise ValueError(
                f"Gripper actuator not found: "
                f"{GRIPPER_ACTUATOR}"
            )

        print("JointManager initialized.")

    # ----------------------------------
    # READ ACTUAL JOINT POSITIONS
    # ----------------------------------

    def get_joint_position(self, joint):

        address = self.qpos_addresses[joint]

        position_rad = self.data.qpos[address]

        return math.degrees(position_rad)

    def get_all_joint_positions(self):

        return {
            name: self.get_joint_position(name)
            for name in ARM_JOINTS
        }

    # ----------------------------------
    # SET ARM JOINT TARGET
    # ----------------------------------

    def set_joint_target(self, joint, target_deg):

        if joint not in self.actuator_ids:
            raise ValueError(
                f"Unknown joint: {joint}"
            )

        # Apply mechanical joint limits.
        minimum, maximum = JOINT_LIMITS[joint]

        target_deg = max(
            minimum,
            min(maximum, float(target_deg))
        )

        actuator_id = self.actuator_ids[joint]

        # Read actuator control range.
        ctrl_min, ctrl_max = (
            self.model.actuator_ctrlrange[actuator_id]
        )

        target_deg = max(
            ctrl_min,
            min(ctrl_max, target_deg)
        )

        # Send target to MuJoCo actuator.
        self.data.ctrl[actuator_id] = target_deg

        return target_deg

    # ----------------------------------
    # GRIPPER CONTROL
    # ----------------------------------

    def set_gripper(self, closed):

        target = (
            GRIPPER_CLOSED
            if closed
            else GRIPPER_OPEN
        )

        actuator_id = self.gripper_id

        self.data.ctrl[actuator_id] = target

        return target

    # ----------------------------------
    # PRINT JOINT INFORMATION
    # ----------------------------------

    def print_joint_positions(self):

        positions = self.get_all_joint_positions()

        print("\nCurrent joint positions:")

        for name, position in positions.items():

            print(
                f"{name:12s}: {position:8.2f} degrees"
            )

