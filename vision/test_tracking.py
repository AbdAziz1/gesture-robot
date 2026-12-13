
import cv2

from vision.camera import Camera
from vision.hand_tracker import HandTracker


def main():

    camera = Camera(camera_index=0)

    tracker = HandTracker(
        max_hands=2,
        detection_confidence=0.6,
        tracking_confidence=0.6
    )

    print("\nHand tracking started.")
    print("Press Q to quit.")

    try:

        while True:

            frame = camera.read()

            if frame is None:
                print("Failed to capture frame.")
                break

            detected_hands, frame = tracker.process(
                frame
            )

            # Display detected hand information.
            for hand in detected_hands:

                print(
                    f"\r{hand['label']} hand detected | "
                    f"Confidence: {hand['confidence']:.2f}",
                    end=""
                )

            cv2.imshow(
                "Gesture Robot - Hand Tracking",
                frame
            )

            # Exit using Q.
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:

        tracker.close()
        camera.release()


if __name__ == "__main__":
    main()
