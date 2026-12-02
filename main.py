import cv2
import time
from src.camera import Camera

def main():
    camera = Camera()

    prev_time = time.perf_counter()

    try:
        while True:
            frame = camera.read()

            now = time.perf_counter()
            fps = 1 / (now - prev_time)
            prev_time = now

            height, width = frame.shape[:2]

            preview = cv2.flip(frame, 1)

            cv2.putText(       # 各種情報を表示
                preview,
                f"{width}x{height} | {fps:.1f} FPS",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

            cv2.imshow("Camera", preview)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        camera.release()
        cv2.destroyAllWindows

if __name__ == "__main__":
    main()