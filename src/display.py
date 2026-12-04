import cv2


class Display:
    # 骨格の接続点インデックス
    CONNECTIONS = [
        (0, 1), (1, 2), (2, 3), (3, 4),
        (0, 5), (5, 6), (6, 7), (7, 8),
        (5, 9), (9, 10), (10, 11), (11, 12),
        (9, 13), (13, 14), (14, 15), (15, 16),
        (13, 17), (17, 18), (18, 19), (19, 20),
        (0, 17)
    ]

    def __init__(self, window_name="VisionPro_onYourPC"):
        self.window_name = window_name

    def draw_landmarks(self, frame, hands, states):
        preview = frame.copy()

        height, width = preview.shape[:2]

        for side, hand in hands.items():
            state = states[side]

            color = (
                (255, 150, 0)
                if side == "Left"
                else (0, 255, 0)
            )

            points = [
                (
                    int(point.x * width),
                    int(point.y * height)
                )
                for point in hand
            ]

            # 骨格の描画
            for a, b in self.CONNECTIONS:
                cv2.line(
                    preview,
                    points[a],
                    points[b],
                    color,
                    2
                )

            # ランドマークの描画
            for point in points:
                cv2.circle(
                    preview,
                    point,
                    3,
                    color,
                    -1
                )

            # ピンチ位置の描画
            if state.position is not None:
                position = tuple(
                    map(int, state.position)
                )

                pinch_color = (
                    (0, 0, 255)
                    if state.pinched
                    else (0, 255, 255)
                )

                cv2.circle(
                    preview,
                    position,
                    8,
                    pinch_color,
                    2
                )

        # 両手がピンチしている場合
        left = states["Left"]
        right = states["Right"]

        if (
            left.pinched
            and right.pinched
            and left.position is not None
            and right.position is not None
        ):
            cv2.line(
                preview,
                tuple(map(int, left.position)),
                tuple(map(int, right.position)),
                (255, 255, 255),
                2
            )

        return cv2.flip(preview, 1)

    def draw_status(
        self, frame, states, hands_distance, fps
    ):
        height, width = frame.shape[:2]

        texts = [
            f"Resolution: {width}x{height}",
            f"FPS: {fps:.1f}"
        ]

        for side, state in states.items():
            ratio = (
                f"{state.ratio:.3f}"
                if state.ratio is not None
                else "---"
            )

            texts.append(
                f"{side}: {state.event.name} | {ratio}"
            )

        distance = (
            f"{hands_distance:.1f} px"
            if hands_distance is not None
            else "---"
        )

        texts.append(f"Hands distance: {distance}")

        for i, text in enumerate(texts):
            cv2.putText(
                frame,
                text,
                (20, 40 + i * 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

    def show(self, frame):
        cv2.imshow(self.window_name, frame)

        return cv2.waitKey(1) & 0xFF != ord("q")

    def release(self):
        cv2.destroyAllWindows()
