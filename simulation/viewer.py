
import queue
import threading
import time

import mujoco
import mujoco.viewer

from robot.model import build_xml
from robot.controller import RobotController

from config.settings import SIMULATION_SUBSTEPS


command_queue = queue.Queue()


def keyboard_interface():

    print("\n========== ROBOT CONTROL ==========")
    print("base +       : Increase base angle")
    print("base -       : Decrease base angle")
    print("shoulder +   : Increase shoulder angle")
    print("shoulder -   : Decrease shoulder angle")
    print("elbow +      : Increase elbow angle")
    print("elbow -      : Decrease elbow angle")
    print("open         : Open gripper")
    print("close        : Close gripper")
    print("toggle       : Toggle gripper")
    print("status       : Show joint positions")
    print("quit         : Close simulation")
    print("===================================\n")

    while True:

        try:
            command = input("Robot command > ").strip().lower()

            command_queue.put(command)

            if command == "quit":
                break

        except (EOFError, KeyboardInterrupt):
            command_queue.put("quit")
            break


def process_command(command, controller):

    if command == "base +":
        controller.move_joint("base", 1)

    elif command == "base -":
        controller.move_joint("base", -1)

    elif command == "shoulder +":
        controller.move_joint("shoulder", 1)

    elif command == "shoulder -":
        controller.move_joint("shoulder", -1)

    elif command == "elbow +":
        controller.move_joint("elbow", 1)

    elif command == "elbow -":
        controller.move_joint("elbow", -1)

    elif command == "open":
        controller.open_gripper()

    elif command == "close":
        controller.close_gripper()

    elif command == "toggle":
        controller.toggle_gripper()

    elif command == "status":
        controller.show_status()

    elif command == "help":
        print("Use base +, shoulder -, elbow +, open, close, status or quit.")

    elif command == "quit":
        return False

    else:
        print("Unknown command. Type help.")

    return True


def main():

    # Generate the original robot model.
    xml = build_xml()

    # Compile MJCF.
    model = mujoco.MjModel.from_xml_string(xml)

    # Create simulation state.
    data = mujoco.MjData(model)

    # Initialize robot controller.
    controller = RobotController(
        model,
        data
    )

    # Start terminal keyboard interface.
    input_thread = threading.Thread(
        target=keyboard_interface,
        daemon=True
    )

    input_thread.start()

    running = True

    print("\nStarting MuJoCo viewer...")

    with mujoco.viewer.launch_passive(
        model,
        data
    ) as viewer:

        while viewer.is_running() and running:

            start_time = time.perf_counter()

            # Process pending terminal commands.
            while not command_queue.empty():

                command = command_queue.get_nowait()

                running = process_command(
                    command,
                    controller
                )

                if not running:
                    break

            if not running:
                break

            # Advance physics.
            for _ in range(SIMULATION_SUBSTEPS):

                mujoco.mj_step(
                    model,
                    data
                )

            # Synchronize graphics.
            viewer.sync()

            # Approximate real-time simulation.
            elapsed = time.perf_counter() - start_time

            frame_time = (
                model.opt.timestep * SIMULATION_SUBSTEPS
            )

            time.sleep(
                max(0.0, frame_time - elapsed)
            )

    print("Simulation closed.")


if __name__ == "__main__":
    main()
