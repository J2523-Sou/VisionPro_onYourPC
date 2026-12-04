import pyautogui
import platform


class InputController:
    # コンストラクタ
    def __init__(self):
        pyautogui.FAILSAFE = True
        self.left_pressed = False

    # 左クリック
    def click(self) -> None:
        pyautogui.click(button="left")

    # # 右クリック
    # def right_click(self) -> None:
    #     pyautogui.click(button="right")

    # # 左クリックを押す
    # def mouse_down(self) -> None:
    #     pyautogui.mouseDown(button="left")

    # # 左クリックを離す
    # def mouse_up(self) -> None:
    #     pyautogui.mouseUp(button="left")

    # # カーソルを指定座標へ移動させる
    # def move_to(self, x: int, y: int) -> None:
    #     pyautogui.moveTo(x, y)

    # # 現在位置から指定距離カーソルを移動させる
    # def move_relative(self, dx: int, dy: int) -> None:
    #     pyautogui.moveRel(dx, dy)

    # # カーソル位置取得
    # def position(self) -> tuple[int, int]:
    #     return tuple(pyautogui.position())

    # # 画面サイズを取得
    # def screen_size(self) -> tuple[int, int]:
    #     return tuple(pyautogui.size())

    # スクロールする
    def scroll(self, amount: int) -> None:
        pyautogui.scroll(amount)

    # 左クリックを指定の状態に変更する
    def set_left_button(self, pressed: bool) -> None:

        # 状態が変化していない場合は何もしない
        if pressed == self.left_pressed:
            return

        if pressed:
            pyautogui.mouseDown(button="left")
            self.left_pressed = True

        else:
            self.release()

    # 終了処理
    def release(self) -> None:
        if not self.left_pressed:
            return

        # 安全停止時でもボタンの解除だけは実行する
        failsafe = pyautogui.FAILSAFE

        try:
            pyautogui.FAILSAFE = False
            pyautogui.mouseUp(button="left")
            self.left_pressed = False

        finally:
            pyautogui.FAILSAFE = failsafe

    # ズーム（キーボードショートカットを用いる）
    def zoom(self, steps: int) -> None:
        if steps == 0:
            return

        modifier = (
            "command"
            if platform.system() == "Darwin"
            else "ctrl"
        )

        key = "=" if steps > 0 else "-"

        for _ in range(abs(steps)):
            pyautogui.hotkey(modifier, key)

