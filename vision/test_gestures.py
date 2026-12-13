
import cv2

from vision.camera import Camera
from vision.hand_tracker import HandTracker
from vision.gesture_detector import GestureDetector


def main():

    camera = Camera(camera_index=0)

    tracker = HandTracker(
        max_hands=2,
        detection_confidence=0.6,
        tracking_confidence=0.6
    )

    detector = GestureDetector()

    print("\nGesture recognition started.")
    print("Press Q to quit.")

    try:

        while True:

            frame = camera.read()

            if frame is None:
                break

            detected_hands, frame = tracker.process(
                frame
            )

            gesture_results = detector.process(
                detected_hands
            )

            # Display gesture results.
            for result in gesture_results:

                label = result["label"]

                if label == "Right":

                    gesture = (
                        result["arm_gesture"]
                        or "No command"
                    )

                    text = f"RIGHT: {gesture.upper()}"

                else:

                    state = (
                        "CLOSED"
                        if result["pinch"]
                        else "OPEN"
                    )

                    text = f"LEFT GRIPPER: {state}"

                cv2.putText(
                    frame,
                    text,
                    (30, 50 if label == "Right" else 90),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 0),
                    2
                )

                if label == "Left":

                    distance = result["pinch_distance"]

                    if distance is not None:

                        cv2.putText(
                            frame,
                            f"Pinch distance: {distance:.2f}",
                            (30, 130),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.6,
                            (255, 255, 0),
                            2
                        )

            cv2.imshow(
                "Gesture Robot - Gesture Recognition",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:

        tracker.close()
        camera.release()


if __name__ == "__main__":
    main()
