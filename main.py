import time
from pathlib import Path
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
    log_path = Path(__file__).resolve().parent / "logs" / "performance.log"
    log_path.parent.mkdir(exist_ok=True)
    event_log_path = log_path.with_name("events.log")

    def log_event(message):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        with event_log_path.open("a", encoding="utf-8") as log:
            log.write(f"{timestamp} {message}\n")
    # ExitStackにより終了処理を一括で実行
    with ExitStack() as stack:

        # カメラインスタンス生成
        camera = Camera()
        stack.callback(camera.release)

        # hand認識器インスタンス生成
        tracker = HandTracker()
        stack.callback(tracker.release)

        # gesture判定器インスタンス生成
        gesture = GestureDetector()

        # 操作判定器インスタンス生成
        interaction = InteractionController()

        # OS操作インスタンス生成
        controller = InputController()
        stack.callback(controller.release)

        # ウィンドウ表示インスタンス生成
        display = Display()
        stack.callback(display.release)

        # FPS計測用
        prev_time = time.perf_counter()

        # デバッグ用
        previous_mode = interaction.mode
        previous_command = InteractionCommand()
        previous_events = {}
        timings = {}
        last_log_time = time.perf_counter()

        while True:

            # カメラ映像取得
            started = time.perf_counter()
            frame = camera.read()
            timings["camera"] = time.perf_counter() - started

            # 縦横比を取得
            height, width = frame.shape[:2]

            # 手のランドマーク認識
            started = time.perf_counter()
            hands = tracker.detect(frame)
            timings["hand"] = time.perf_counter() - started

            # ジェスチャー判定
            started = time.perf_counter()
            states = gesture.detect(
                hands,
                width,
                height
            )
            timings["gesture"] = time.perf_counter() - started

            # 操作命令の生成
            started = time.perf_counter()
            command = interaction.update(
                states,
                gesture.hands_distance,
                height
            )
            timings["interaction"] = time.perf_counter() - started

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

                    log_event(
                        f"[{side}] detected={state.detected} "
                        f"armed={state.armed} pinched={state.pinched} "
                        f"event={state.event.name} ratio={state.ratio}"
                    )

                    previous_events[side] = current_event

            # 操作モードが変化した場合
            if previous_mode != interaction.mode:

                log_event(
                    f"[MODE] {previous_mode.name} -> {interaction.mode.name}"
                )

                previous_mode = interaction.mode

            # 操作命令が変化した場合
            if command != previous_command:
                log_event(f"[COMMAND] {command}")

            previous_command = command

            # -------------------------
            # OSへの操作命令
            # -------------------------

            # マウスボタンの押下・解除
            started = time.perf_counter()
            controller.set_left_button(
                command.pressed
            )

            # クリック
            if command.click:
                controller.click()
                log_event("[INPUT] CLICK")

            # スクロール
            if command.scroll != 0:
                controller.scroll(command.scroll)
                log_event(f"[INPUT] SCROLL: {command.scroll}")

            # 拡大・縮小
            if command.zoom != 0:
                controller.zoom(command.zoom)
                log_event(f"[INPUT] ZOOM: {command.zoom}")
            timings["controller"] = time.perf_counter() - started

            # -------------------------
            # FPS計算
            # -------------------------

            now = time.perf_counter()
            fps = 1 / max(now - prev_time, 1e-9)
            prev_time = now

            # -------------------------
            # ウィンドウ描画
            # -------------------------

            # started = time.perf_counter()
            # preview = display.draw_landmarks(
            #     frame,
            #     hands,
            #     states
            # )

            # display.draw_status(
            #     preview,
            #     states,
            #     gesture.hands_distance,
            #     fps
            # )

            # keep_running = display.show(preview)
            # timings["display"] = time.perf_counter() - started

            pinch_sides = [
                side for side, state in states.items()
                if state.event.name == "PINCH_START"
            ]
            now = time.perf_counter()
            if pinch_sides or now - last_log_time >= 0.5:
                values = " ".join(
                    f"{name}={duration * 1000:.2f}ms"
                    for name, duration in timings.items()
                )
                with log_path.open("a", encoding="utf-8") as log:
                    log.write(
                        f"{time.strftime('%Y-%m-%d %H:%M:%S')} "
                        f"fps={fps:.1f} {values} "
                        f"pinch_start={','.join(pinch_sides) or '-'}\n"
                    )
                last_log_time = now

            # if not keep_running:
            #     break


if __name__ == "__main__":
    main()
