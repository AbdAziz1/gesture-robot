
import time

import cv2
import mujoco
import mujoco.viewer

from robot.model import build_xml
from robot.controller import RobotController

from vision.camera import Camera
from vision.hand_tracker import HandTracker
from vision.gesture_detector import GestureDetector

from control.gesture_mapper import GestureMapper
from control.smoothing import GestureSmoother

from control.motion_mapper import MotionMapper
from control.smoothing import (
    GestureSmoother,
    WristSmoother
)

from config.settings import (
    SIMULATION_SUBSTEPS,
    CAMERA_INDEX,
    HAND_DETECTION_CONFIDENCE,
    HAND_TRACKING_CONFIDENCE,
    GESTURE_MINIMUM_CONFIDENCE,
    ARM_CONFIRMATION_FRAMES,
    GRIPPER_CONFIRMATION_FRAMES,
    HAND_DEADZONE,
    GESTURE_JOINT_STEP,
    GESTURE_REPEAT_INTERVAL,
    WRIST_SMOOTHING_ALPHA,
    MAX_WRIST_JUMP,
)

def draw_status(frame, active_joint, gripper_closed):

    # Display selected joint.
    joint_text = (
        active_joint.upper()
        if active_joint
        else "NONE"
    )

    cv2.putText(
        frame,
        f"Active Joint: {joint_text}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    # Display gripper state.
    if gripper_closed:

        gripper_text = "CLOSED"

    else:

        gripper_text = "OPEN"

    cv2.putText(
        frame,
        f"Gripper: {gripper_text}",
        (20, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 150, 0),
        2
    )

    # Display instructions.
    cv2.putText(
        frame,
        "E: STOP | R: RESUME | Q: QUIT",
        (20, 160),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 0, 255),
        2
    )

    return frame


def main():

    camera = None
    tracker = None

    try:

        # ----------------------------------
        # 1. INITIALIZE MUJOCO
        # ----------------------------------

        print("\nBuilding robot model...")

        xml = build_xml()

        model = mujoco.MjModel.from_xml_string(xml)

        data = mujoco.MjData(model)

        controller = RobotController(
            model,
            data
        )

        print("MuJoCo initialized.")

        # ----------------------------------
        # 2. INITIALIZE VISION
        # ----------------------------------

        print("\nInitializing camera...")

        camera = Camera(
            camera_index=CAMERA_INDEX
        )

        tracker = HandTracker(
            max_hands=2,
            detection_confidence=HAND_DETECTION_CONFIDENCE,
            tracking_confidence=HAND_TRACKING_CONFIDENCE
        )

        detector = GestureDetector()

        # ----------------------------------
        # 3. INITIALIZE CONTROL
        # ----------------------------------

        mapper = GestureMapper(
            minimum_confidence=GESTURE_MINIMUM_CONFIDENCE
        )

        smoother = GestureSmoother(
            arm_frames=ARM_CONFIRMATION_FRAMES,
            gripper_frames=GRIPPER_CONFIRMATION_FRAMES
        )

        motion_mapper = MotionMapper(
            deadzone=HAND_DEADZONE
        )

        wrist_smoother = WristSmoother(
            alpha=WRIST_SMOOTHING_ALPHA,
            max_jump=MAX_WRIST_JUMP
        )




        # ----------------------------------
        # 4. CONTROL STATE
        # ----------------------------------

        active_joint = None

        # Prevent unnecessary repeated gripper commands.
        last_applied_gripper = controller.gripper_closed

        # Joint movement timing.
        last_joint_command_time = 0.0
        last_joint_move_time = 0.0

        emergency_stopped = False

        # ----------------------------------
        # 5. START SIMULATION
        # ----------------------------------

        print("\nStarting gesture-controlled robot...")

        print("\nGESTURE CONTROLS")
        print("--------------------------------")
        print("Right index              -> Base")
        print("Right index + middle     -> Shoulder")
        print("Right index + middle + ring -> Elbow")
        print("Left thumb-index pinch   -> Close gripper")
        print("Left pinch released      -> Open gripper")
        print("Q                        -> Exit")
        print("--------------------------------\n")

        with mujoco.viewer.launch_passive(
            model,
            data
        ) as viewer:

            running = True

            while viewer.is_running() and running:

                start_time = time.perf_counter()

                # ----------------------------------
                # 6. CAPTURE CAMERA FRAME
                # ----------------------------------

                frame = camera.read()

                if frame is not None:

                    # ----------------------------------
                    # 7. TRACK HANDS
                    # ----------------------------------

                    detected_hands, frame = tracker.process(
                        frame
                    )

                    # ----------------------------------
                    # 8. DETECT GESTURES
                    # ----------------------------------

                    gesture_results = detector.process(
                        detected_hands
                    )

                    # Find right-hand wrist position.


                    right_fingertip_x = None

                    for hand in detected_hands:
                        if hand["label"] == "Right":
                            right_fingertip_x = hand["landmarks"][8][0]
                            break



                    if right_fingertip_x is not None:
                        smoothed_fingertip_x = wrist_smoother.update(
                            right_fingertip_x
                        )
                    else:
                        smoothed_fingertip_x = None
                        wrist_smoother.reset()
                        motion_mapper.reset()


                    # ----------------------------------
                    # 9. MAP GESTURES TO COMMANDS
                    # ----------------------------------

                    command = mapper.map_gestures(
                        gesture_results
                    )

                    # ----------------------------------
                    # 10. STABILIZE GESTURES
                    # ----------------------------------

                    stable_command = smoother.update(
                        command
                    )

                    active_joint = stable_command.active_joint

                    # ----------------------------------
                    # 11. CONTROL ARM JOINTS
                    # ----------------------------------

                    current_time = time.perf_counter()


                    # ----------------------------------
                    # BIDIRECTIONAL ARM CONTROL
                    # ----------------------------------


                    direction = motion_mapper.update(
                        active_joint,
                        smoothed_fingertip_x
                    )

                    if (
                        not emergency_stopped
                        and active_joint is not None
                        and direction != 0
                        and time.time() - last_joint_move_time >= GESTURE_REPEAT_INTERVAL
                    ):
                        controller.move_joint(
                            active_joint,
                            direction,
                            step=GESTURE_JOINT_STEP
                        )

                        last_joint_move_time = time.time()


                    # ----------------------------------
                    # 12. CONTROL GRIPPER
                    # ----------------------------------

                    gripper_state = stable_command.gripper_closed

                    if gripper_state is not None:

                        if gripper_state != last_applied_gripper:

                            if gripper_state:

                                controller.close_gripper()

                            else:

                                controller.open_gripper()

                            last_applied_gripper = gripper_state

                    if not emergency_stopped and gripper_state is not None:

                        if gripper_state != last_applied_gripper:

                            if gripper_state:
                                controller.close_gripper()
                            else:
                                controller.open_gripper()

                            last_applied_gripper = gripper_state
                    # ----------------------------------
                    # 13. DISPLAY CAMERA STATUS
                    # ----------------------------------

                    frame = draw_status(
                        frame,
                        active_joint,
                        controller.gripper_closed
                    )

                    cv2.imshow(
                        "Gesture Robot Control",
                        frame
                    )

                    key = cv2.waitKey(1) & 0xFF

                    if key == ord("q"):

                        running = False

                    elif key == ord("e"):

                        emergency_stopped = True

                        motion_mapper.reset()
                        wrist_smoother.reset()

                        print("EMERGENCY STOP: Gesture commands disabled.")

                    elif key == ord("r"):

                        emergency_stopped = False

                        motion_mapper.reset()
                        wrist_smoother.reset()
                        smoother.reset()

                        print("Gesture control resumed. Reacquiring gestures.")

                # ----------------------------------
                # 14. ADVANCE MUJOCO PHYSICS
                # ----------------------------------

                for _ in range(SIMULATION_SUBSTEPS):

                    mujoco.mj_step(
                        model,
                        data
                    )

                # ----------------------------------
                # 15. UPDATE VIEWER
                # ----------------------------------

                viewer.sync()

                # Maintain approximate simulation timing.
                elapsed = time.perf_counter() - start_time

                frame_time = (
                    model.opt.timestep
                    * SIMULATION_SUBSTEPS
                )

                time.sleep(
                    max(0.0, frame_time - elapsed)
                )

    except KeyboardInterrupt:

        print("\nInterrupted by user.")

    finally:

        # ----------------------------------
        # 16. RELEASE RESOURCES
        # ----------------------------------

        if tracker is not None:

            tracker.close()

        if camera is not None:

            camera.release()

        cv2.destroyAllWindows()

        print("\nGesture robot application closed.")


if __name__ == "__main__":

    main()
