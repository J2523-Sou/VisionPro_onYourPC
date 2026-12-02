import cv2
import math
from src.camera import Camera
from src.hand import HandTracker

def main():
    camera = Camera()
    handtracker = HandTracker()

    try:
        while True:
            frame = camera.read()
            hands = handtracker.detect(frame)

            height, width = frame.shape[:2]

            if hands:
                hand = hands[0]

                thumb = hand[4]
                index = hand[8]

                p1 = (int(thumb.x * width), int(thumb.y * height))
                p2 = (int(index.x * width), int(index.y * height))

                distance = math.dist(p1, p2)

                # # print(distance)
                # if distance < 40:
                #     print("clicked")

                cv2.circle(frame, p1, 5, (0, 255, 0), -1)
                cv2.circle(frame, p2, 5, (0, 255, 0), -1)
                cv2.line(frame, p1, p2, (0, 255, 0), 2)

            cv2.imshow("Hand Tracking", cv2.flip(frame, 1))

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        handtracker.release()
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()