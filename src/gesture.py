# gesture.py
# 手のランドマークからイベントを判定する処理

import math
from enum import Enum, auto
from dataclasses import dataclass

# イベント判定
class Gesture(Enum):
    NONE = auto()
    PINCH_START = auto()
    PINCH_HOLD = auto()
    PINCH_END = auto()
    TRACKING_LOST = auto()

# 状態格納用
@dataclass
class HandState:
    detected: bool = False
    pinched: bool = False
    armed: bool = False

    ratio: float | None = None
    position: tuple[float, float] | None = None

    event: Gesture = Gesture.NONE

# 判定処理本体
class GestureDetector:
    # コンストラクタ
    def __init__(self):
        self.start_threshold = 0.18
        self.end_threshold = 0.35

        self.status = {
            "Left": HandState(),
            "Right": HandState()
        }

        self.hands_distance: float | None = None

    # 2点間のピクセル座標計算
    @staticmethod
    def distance(p1, p2, width, height):
        return math.dist(
            (p1.x * width, p1.y * height),
            (p2.x * width, p2.y * height)
        )

    # 手の状態を更新する
    def update_hand(self, side, hand, width, height):
        state = self.status[side]

        # 前回のイベントを初期化
        state.event = Gesture.NONE

        # 手の認識消失
        if hand is None:
            self.reset_hand(side)
            return

        # 親指と人差し指の距離
        d = self.distance(
            hand[4], hand[8],
            width, height
        )

        # 手の基準長
        L = self.distance(
            hand[0], hand[9],
            width, height
        )

        # 不正な距離への対策
        if (
            not math.isfinite(d)
            or not math.isfinite(L)
            or L <= 1e-6
        ):
            self.reset_hand(side)
            return

        # 手の認識状態を更新
        state.detected = True

        # 正規化距離
        state.ratio = d / L

        # ピンチ位置
        state.position = (
            (hand[4].x + hand[8].x) / 2 * width,
            (hand[4].y + hand[8].y) / 2 * height
        )

        # 操作の有効化
        if not state.armed:
            if state.ratio >= self.end_threshold:
                state.armed = True

            return

        # ピンチ開始判定
        if not state.pinched:
            if state.ratio <= self.start_threshold:
                state.pinched = True
                state.event = Gesture.PINCH_START

            return

        # ピンチ終了判定
        if state.ratio >= self.end_threshold:
            state.pinched = False
            state.event = Gesture.PINCH_END

            return

        # ピンチ継続
        state.event = Gesture.PINCH_HOLD

    # 外部から呼び出される関数
    def detect(self, hands, width, height):
        for side in self.status:
            self.update_hand(
                side,
                hands.get(side),
                width,
                height
            )

        self.update_hands_distance()

        return self.status

    # ピンチ位置間の距離を計算
    def update_hands_distance(self):
        left = self.status["Left"]
        right = self.status["Right"]

        if (
            left.pinched
            and right.pinched
            and left.position is not None
            and right.position is not None
        ):
            self.hands_distance = math.dist(
                left.position,
                right.position
            )
        else:
            self.hands_distance = None

    # HandStateを初期化
    def reset_hand(self, side):
        was_detected = self.status[side].detected

        self.status[side] = HandState()

        if was_detected:
            self.status[side].event = Gesture.TRACKING_LOST

    # 左右両方のHandStateを初期化
    def result(self):
        self.reset_hand("Left")
        self.reset_hand("Right")

        self.hands_distance = None