
import cv2


class Camera:

    def __init__(self, camera_index=0):

        self.camera_index = camera_index

        self.cap = cv2.VideoCapture(
            camera_index,
            cv2.CAP_DSHOW
        )

        if not self.cap.isOpened():
            raise RuntimeError(
                "Unable to open webcam."
            )

        # Camera resolution.
        self.cap.set(
            cv2.CAP_PROP_FRAME_WIDTH,
            1280
        )

        self.cap.set(
            cv2.CAP_PROP_FRAME_HEIGHT,
            720
        )

        print("Camera initialized.")

    def read(self):

        success, frame = self.cap.read()

        if not success:
            return None

        # Mirror image for natural interaction.
        frame = cv2.flip(frame, 1)

        return frame

    def release(self):

        if self.cap is not None:
            self.cap.release()

        cv2.destroyAllWindows()

        print("Camera released.")
