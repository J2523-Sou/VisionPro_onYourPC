# interaction.py
# 手のイベントから操作に変換する処理

import math
import time
from enum import Enum, auto
from dataclasses import dataclass
from src.gesture import Gesture, HandState

# 操作の定義
class InteractionMode(Enum):
    IDLE = auto()
    PENDING = auto()
    HOLD = auto()
    SCROLL = auto()
    ZOOM = auto()
    BLOCKED = auto()

# 外部へ渡す値
@dataclass(frozen=True)
class InteractionCommand:
    pressed: bool = False
    click: bool = False
    scroll: int = 0
    zoom: int = 0

# 処理本体
class InteractionController:
    # コンストラクタ
    def __init__(self):
        self.mode = InteractionMode.IDLE
        self.active_hand: str | None = None

        self.start_time = 0.0
        self.start_y = 0.0
        self.last_y = 0.0
        self.last_distance = 0.0

        # 操作判定パラメータ
        self.hold_time = 0.5
        self.scroll_threshold = 0.05
        self.scroll_step = 0.01
        self.zoom_step = 1.5

    # 操作状態の初期化
    def reset(self):
        self.mode = InteractionMode.IDLE
        self.active_hand = None

        self.start_time = 0.0
        self.start_y = 0.0
        self.last_y = 0.0
        self.last_distance = 0.0

    # 操作を停止する
    def block(self) -> InteractionCommand:
        self.reset()
        self.mode = InteractionMode.BLOCKED

        return InteractionCommand()

    # 判定関数
    def update(
        self,
        states: dict[str, HandState],
        hands_distance: float | None,
        height: int
    ) -> InteractionCommand:

        now = time.monotonic()

        # 現在ピンチしている手を取得
        pinched = [
            side
            for side, state in states.items()
            if state.detected and state.pinched
        ]

        # 不正な画像サイズへの対策
        if height <= 0:
            return self.block()

        # 操作禁止状態
        if self.mode == InteractionMode.BLOCKED:
            if not pinched:
                self.reset()

            return InteractionCommand()

        # ズーム中の処理
        if self.mode == InteractionMode.ZOOM:
            if (
                len(pinched) != 2
                or hands_distance is None
                or not math.isfinite(hands_distance)
                or hands_distance <= 1e-6
            ):
                return self.block()

            return self.update_zoom(hands_distance)

        # 操作中の手の認識消失
        if self.active_hand is not None:
            active_state = states.get(self.active_hand)

            if (
                active_state is None
                or not active_state.detected
            ):
                return self.block()

        # 両手ピンチによるズーム開始
        if len(pinched) == 2:
            if (
                hands_distance is not None
                and math.isfinite(hands_distance)
                and hands_distance > 1e-6
            ):
                self.mode = InteractionMode.ZOOM
                self.active_hand = None
                self.last_distance = hands_distance

            else:
                return self.block()

            return InteractionCommand()

        # 新しい操作の開始
        if self.mode == InteractionMode.IDLE:
            for side in pinched:
                state = states[side]

                if (
                    state.event == Gesture.PINCH_START
                    and state.position is not None
                ):
                    self.active_hand = side
                    self.start_time = now

                    self.start_y = (
                        state.position[1] / height
                    )

                    self.last_y = self.start_y
                    self.mode = InteractionMode.PENDING

                    break

            return InteractionCommand()

        # 操作対象の手を取得
        if self.active_hand is None:
            return self.block()

        state = states.get(self.active_hand)

        if state is None:
            return self.block()

        # ピンチ終了
        if not state.pinched:

            # PENDINGのまま指を離した場合はクリック
            clicked = (
                self.mode == InteractionMode.PENDING
                and state.event == Gesture.PINCH_END
            )

            self.reset()

            return InteractionCommand(click=clicked)

        # ピンチ位置の確認
        if state.position is None:
            return self.block()

        y = state.position[1] / height

        if not math.isfinite(y):
            return self.block()

        # 操作内容の判定
        if self.mode == InteractionMode.PENDING:

            movement = abs(y - self.start_y)
            elapsed = now - self.start_time

            # 手を動かした場合はスクロール
            if movement >= self.scroll_threshold:
                self.mode = InteractionMode.SCROLL

            # 静止状態を維持した場合は長押し
            elif elapsed >= self.hold_time:
                self.mode = InteractionMode.HOLD

            else:
                return InteractionCommand()

        # 長押し処理
        if self.mode == InteractionMode.HOLD:
            return InteractionCommand(pressed=True)

        # スクロール処理
        if self.mode == InteractionMode.SCROLL:
            return self.update_scroll(y)

        return InteractionCommand()

    # スクロール量の計算
    def update_scroll(
        self,
        y: float
    ) -> InteractionCommand:

        # 前回の基準位置からの移動量
        delta = y - self.last_y

        steps = math.trunc(
            delta / self.scroll_step
        )

        # 1フレームあたりのスクロール量を制限
        steps = max(-5, min(5, steps))

        # 処理済みの移動量を基準位置に反映
        self.last_y += steps * self.scroll_step

        return InteractionCommand(scroll=-steps)

    # ズーム量の計算
    def update_zoom(
        self,
        distance: float
    ) -> InteractionCommand:

        if self.last_distance <= 1e-6:
            self.last_distance = distance
            return InteractionCommand()

        # 前回の基準距離に対する倍率
        ratio = distance / self.last_distance

        steps = math.trunc(
            math.log(ratio)
            / math.log(self.zoom_step)
        )

        # 1フレームあたりのズーム量を制限
        steps = max(-2, min(2, steps))

        # 処理済みの倍率を基準距離に反映
        self.last_distance *= self.zoom_step ** steps

        return InteractionCommand(zoom=steps)
