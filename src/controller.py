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

    # 右クリック
    def right_click(self) -> None:
        pyautogui.click(button="right")

    # スクロールダウン
    def mouse_down(self) -> None:
        pyautogui.mouseDown(button="left")

    # スクロールアップ
    def mouse_up(self) -> None:
        pyautogui.mouseUp(button="left")

    # 
    def move_to(self, x: int, y: int) -> None:
        pyautogui.moveTo(x, y)

    def move_relative(self, dx: int, dy: int) -> None:
        pyautogui.moveRel(dx, dy)

    # カーソル位置取得
    def position(self) -> tuple[int, int]:
        return tuple(pyautogui.position())

    def screen_size(self) -> tuple[int, int]:
        return tuple(pyautogui.size())

    def scroll(self, amount: int) -> None:
        pyautogui.scroll(amount)

    def set_left_button(self, pressed: bool) -> None:

        # 状態が変化していない場合は何もしない
        if pressed == self.left_pressed:
            return

        if pressed:
            pyautogui.mouseDown(button="left")
            self.left_pressed = True

        else:
            self.release()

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

