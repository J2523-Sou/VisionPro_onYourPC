# hand.py
# 手のランドマークを検出して返す処理

import cv2
import mediapipe as mp
import time
from pathlib import Path
from mediapipe.tasks.python.components.containers.landmark import(
    NormalizedLandmark
)


class HandTracker:
    def __init__(self):

        # modelのパス
        model_path = (
            Path(__file__).resolve().parents[1]
            / "models"
            / "hand_landmarker.task"
        )

        # mediapipe初期設定
        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_path="models/hand_landmarker.task"
            ),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_hands=2
        )

        self.landmaker = (
            mp.tasks.vision.HandLandmarker.create_from_options(options)
        )

        self.last_timestamp = -1

    # 手のランドマークを返す
    def detect(self, frame) -> dict[str, list[NormalizedLandmark]]:

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        timestamp = time.monotonic_ns() // 1_000_000
        timestamp = max(timestamp, self.last_timestamp + 1)

        self.last_timestamp = timestamp

        # 検出処理
        result = self.landmaker.detect_for_video(
            image, timestamp
        )

        hands = {}
        ambiguous = set()

        for landmarks, handedness in zip (
            result.hand_landmarks,
            result.handedness
        ):
            if not handedness:
                continue

            side = handedness[0].category_name

            if side not in ("Left", "Right"):
                continue

            if side in hands:
                ambiguous.add(side)

            hands[side] = landmarks

        for side in ambiguous:
            hands.pop(side, None)

        return hands

    # 終了処理
    def release(self):
        self.landmaker.close()