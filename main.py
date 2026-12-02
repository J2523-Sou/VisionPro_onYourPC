
import time

from contextlib import ExitStack

from src.camera import Camera
from src.hand import HandTracker
from src.gesture import GestureDetector
from src.display import Display
from src.interaction import (
    InteractionController,
    InteractionCommand
)
from src.controller import InputController


def main():
    with ExitStack() as stack:

        # カメラ初期化
        camera = Camera()
        stack.callback(camera.release)

        # 手の認識器初期化
        tracker = HandTracker()
        stack.callback(tracker.release)

        # ジェスチャー判定器
        gesture = GestureDetector()

        # 操作判定器
        interaction = InteractionController()

        # OS操作
        controller = InputController()
        stack.callback(controller.release)

        # ウィンドウ表示
        display = Display()
        stack.callback(display.release)

        # FPS計測用
        prev_time = time.perf_counter()

        # デバッグ用
        previous_mode = interaction.mode
        previous_command = InteractionCommand()
        previous_events = {}

        while True:

            # カメラ映像取得
            frame = camera.read()

            height, width = frame.shape[:2]

            # 手のランドマーク認識
            hands = tracker.detect(frame)

            # ジェスチャー判定
            states = gesture.detect(
                hands,
                width,
                height
            )

            # 操作命令の生成
            command = interaction.update(
                states,
                gesture.hands_distance,
                height
            )

            # -------------------------
            # デバッグ出力
            # -------------------------

            # 手の状態が変化した場合
            for side, state in states.items():

                current_event = (
                    state.detected,
                    state.armed,
                    state.pinched,
                    state.event
                )

                if previous_events.get(side) != current_event:

                    print(
                        f"[{side}]",
                        f"detected={state.detected}",
                        f"armed={state.armed}",
                        f"pinched={state.pinched}",
                        f"event={state.event.name}",
                        f"ratio={state.ratio}"
                    )

                    previous_events[side] = current_event

            # 操作モードが変化した場合
            if previous_mode != interaction.mode:

                print(
                    "[MODE]",
                    previous_mode.name,
                    "->",
                    interaction.mode.name
                )

                previous_mode = interaction.mode

            # 操作命令が変化した場合
            if command != previous_command:
                print("[COMMAND]", command)

            previous_command = command

            # -------------------------
            # OSへの操作命令
            # -------------------------

            # マウスボタンの押下・解除
            controller.set_left_button(
                command.pressed
            )

            # クリック
            if command.click:
                controller.click()
                print("[INPUT] CLICK")

            # スクロール
            if command.scroll != 0:
                controller.scroll(command.scroll)
                print("[INPUT] SCROLL:", command.scroll)

            # 拡大・縮小
            if command.zoom != 0:
                controller.zoom(command.zoom)
                print("[INPUT] ZOOM:", command.zoom)

            # -------------------------
            # FPS計算
            # -------------------------

            now = time.perf_counter()
            fps = 1 / max(now - prev_time, 1e-9)
            prev_time = now

            # -------------------------
            # ウィンドウ描画
            # -------------------------

            preview = display.draw_landmarks(
                frame,
                hands,
                states
            )

            display.draw_status(
                preview,
                states,
                gesture.hands_distance,
                fps
            )

            if not display.show(preview):
                break


if __name__ == "__main__":
    main()
